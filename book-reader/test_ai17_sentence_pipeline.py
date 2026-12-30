"""AI17 phases 1-3: traceable items, grouping, Groq componentialisation (no downloads)."""

import json
import re
import tempfile
from pathlib import Path

import numpy as np

import groq_interpreter
import notes
import relationship_detector as detector
import relationship_store
import relationship_validator
import sentence_parser

BOOK = {"id": "b", "title": "Physics", "chapters": [{
    "title": "UNIT 3 HEAT MEASUREMENT", "page_start": 51,
    "sentences": ["3.1 Heat Capacity", "Heat capacity is the heat needed to raise temperature by one kelvin.",
                  "(i) solids", "(ii) liquids"]
                 + [f"Heat sentence number {n} about warming bodies in the laboratory." for n in range(8)]
                 + [f"Viscosity sentence number {n} about thick flowing fluids and drag." for n in range(8)],
    "sentence_pages": [51] * 12 + [52] * 8}]}


def fake_embed(texts):
    return np.array([[0.0, 1.0] if "Viscosity" in t else [1.0, 0.0] for t in texts])


def main():
    items = sentence_parser.parse_chapter(BOOK, 0)
    assert [i["id"] for i in items] == [i["id"] for i in sentence_parser.parse_chapter(BOOK, 0)]
    assert len({i["id"] for i in items}) == len(items) == 20
    assert [i["kind"] for i in items[:4]] == ["heading", "sentence", "list", "list"]
    assert items[1]["heading"] == "3.1 Heat Capacity" and items[-1]["page"] == 52
    assert items[0]["prev"] is None and items[1]["prev"] == items[0]["id"]

    for embed in (None, fake_embed):
        groups = detector.group_items(items, embed)
        assert [i["id"] for g in groups for i in g] == [i["id"] for i in items]  # nothing lost
    assert any(g[0]["text"].startswith("Viscosity") for g in detector.group_items(items, fake_embed))
    pairs = detector.related_pairs(items, fake_embed)
    assert pairs and all(b["position"] - a["position"] >= 5 for _, a, b in pairs)

    # --- phase 3: Groq componentialisation with a fake callable ---
    groups3 = detector.group_items(items, fake_embed)
    calls = []

    def fake_groq(message, context=""):
        calls.append(message)
        m = re.search(r"\[([0-9a-f]{12})\]", message)
        first = m.group(1) if m else "?"
        payload = {"components": [
            {"kind": "concept", "text": "A component.", "sentence_ids": [first]},
            {"kind": "fact", "text": "Bogus citation.", "sentence_ids": ["unknown-id-000"]},
            {"kind": "nonsense", "text": "Bad kind.", "sentence_ids": [first]},
        ]}
        return {"reply": "```json\n" + json.dumps(payload) + "\n```"}

    by_id = {i["id"]: i for i in items}
    batches3 = groq_interpreter.batch_groups(groups3, 5)
    assert batches3 and all(len(b) <= 5 for b in batches3), batches3  # groups split to <=5
    with tempfile.TemporaryDirectory() as tmp:
        progress = Path(tmp) / "progress.jsonl"
        records = groq_interpreter.componentialise(groups3, items, fake_groq, progress)
        assert len(calls) == len(batches3)  # one Groq call per batch
        assert len(records) == len(batches3)
        covered = set()
        for rec in records:
            assert rec["sentence_ids"] and set(rec["sentence_ids"]) <= {i["id"] for i in items}
            assert len(rec["components"]) == 1, rec  # bogus id + bad kind dropped
            comp = rec["components"][0]
            assert comp["kind"] == "concept" and comp["sources"], comp
            src = comp["sources"][0]
            assert src["id"] == comp["sentence_ids"][0] and src["text"] == by_id[src["id"]]["text"]
            assert src["page"] == by_id[src["id"]]["page"]  # original sentence kept
            covered.update(rec["sentence_ids"])
        assert covered == {i["id"] for i in items}  # every item id covered
        assert len(progress.read_text(encoding="utf-8").splitlines()) == len(batches3)
        again = groq_interpreter.componentialise(groups3, items, fake_groq, progress)
        assert len(calls) == len(batches3) and again == records  # resume: no new calls

    # --- memory check: notes already covering ids skip their batches ---
    with tempfile.TemporaryDirectory() as tmp:
        progress_m = Path(tmp) / "m.jsonl"
        root_m = Path(tmp) / "notes"
        cover = [{"key": f"cover{n}", "components": [
            {"kind": "concept", "text": f"Covered statement {n}.", "sentence_ids": [i["id"]]}
        ]} for n, i in enumerate(items)]
        relationship_store.save_components(cover, items, root=root_m, subject="Physics")
        before = len(calls)
        out_m = groq_interpreter.componentialise(groups3, items, fake_groq, progress_m, root=root_m)
        assert len(calls) == before and out_m == []  # all ids in notes: zero calls

        # partial note: only the uncovered batches are called
        progress_p = Path(tmp) / "p.jsonl"
        root_p = Path(tmp) / "notes_partial"
        cover1 = [{"key": "partial", "components": [
            {"kind": "concept", "text": "Partial coverage statement.",
             "sentence_ids": [i["id"] for i in batches3[0]]}]}]
        relationship_store.save_components(cover1, items, root=root_p, subject="Physics")
        before = len(calls)
        out_p = groq_interpreter.componentialise(groups3, items, fake_groq, progress_p, root=root_p)
        assert len(calls) == before + len(batches3) - 1  # covered batch skipped
        assert len(out_p) == len(batches3) - 1

    # --- failure injection: a raising batch writes no progress and is retried ---
    with tempfile.TemporaryDirectory() as tmp:
        progress_f = Path(tmp) / "f.jsonl"
        target = batches3[0][0]["id"]
        before = len(calls)

        def flaky(message, context=""):
            if target in message:
                raise RuntimeError("transient Groq failure")
            return fake_groq(message, context)

        out_f = groq_interpreter.componentialise(groups3, items, flaky, progress_f)
        assert len(calls) == before + len(batches3) - 1  # failing call never reached fake_groq
        assert len(out_f) == len(batches3) - 1
        lines = progress_f.read_text(encoding="utf-8").splitlines()
        assert len(lines) == len(batches3) - 1  # failed batch wrote no progress
        out_r = groq_interpreter.componentialise(groups3, items, fake_groq, progress_f)
        assert len(calls) == before + len(batches3)  # only the failed batch retried
        assert len(out_r) == len(batches3)
        assert len(progress_f.read_text(encoding="utf-8").splitlines()) == len(batches3)

    # --- phase 4: validation + store (bad refs rejected, rerun adds nothing) ---
    heat_id = items[1]["id"]   # "Heat capacity is the heat needed to raise temperature by one kelvin."
    other_id = items[4]["id"]  # a generated heat sentence, same heading
    good_comp = {"kind": "concept", "text": "Heat capacity needs one kelvin per degree.",
                 "sentence_ids": [heat_id]}
    records4 = [
        {"key": "k1", "components": [
            good_comp,
            {"kind": "fact", "text": "It takes 42 kelvin.", "sentence_ids": [heat_id]},
            {"kind": "fact", "text": "Heat capacity is not measured in kelvin.", "sentence_ids": [heat_id]},
            {"kind": "fact", "text": "Ghost ref.", "sentence_ids": ["deadbeef0000"]},
        ]},
        {"key": "k2", "components": [{**good_comp, "sentence_ids": [other_id]}]},  # duplicate
    ]
    good4, problems4 = relationship_validator.check_components(records4, items)
    assert len(problems4) == 3, problems4
    assert sum(len(r["components"]) for r in good4) == 2  # the good one, twice
    reasons = " ".join(p for prob in problems4 for p in prob["problems"])
    assert "unknown sentence id" in reasons and "number 42" in reasons and "negation" in reasons

    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp) / "notes"
        summary = relationship_store.save_components(good4, items, root=root, subject="Physics")
        assert summary == {"saved": 1, "unchanged": 0, "skipped": 0, "merged": 1}, summary
        note = notes.load_note(["Physics", "3.1 Heat Capacity"], root)
        assert note and note["verified"] is False and note["definition"]
        assert note["ai17_components"][0]["count"] == 2  # merged duplicate
        assert note["ai17_components"][0]["first_id"] == heat_id
        assert note["ai17_components"][0]["occurrences"] == [  # every location recorded, statement once
            {"id": heat_id, "page": 51}, {"id": other_id, "page": 51}]
        again4 = relationship_store.save_components(good4, items, root=root, subject="Physics")
        assert again4["saved"] == 0 and again4["unchanged"] == 1, again4  # rerun adds nothing twice

    # --- phase 5: end-to-end rerun (fakes; resume + idempotent store) ---
    with tempfile.TemporaryDirectory() as tmp:
        prog5 = Path(tmp) / "p5.jsonl"
        root5 = Path(tmp) / "notes5"
        before = len(calls)
        out = groq_interpreter.run_unit(BOOK, 0, embed=fake_embed, call_fn=fake_groq,
                                        progress_path=prog5, root=root5, subject="Physics")
        assert out["items"] == 20 and out["batches"] > 0, out
        assert out["accepted"] == out["batches"] and out["rejected"] == 0, out
        assert out["saved"] == 1 and out["merged"] == 1, out  # one heading, one statement
        assert len(calls) - before == out["batches"]  # batches = Groq call count
        note5 = notes.load_note(["Physics", "3.1 Heat Capacity"], root5)
        entry = note5["ai17_components"][0]
        assert entry["count"] == out["batches"] and len(entry["occurrences"]) == out["batches"], entry
        out2 = groq_interpreter.run_unit(BOOK, 0, embed=fake_embed, call_fn=fake_groq,
                                         progress_path=prog5, root=root5, subject="Physics")
        assert out2["saved"] == 0 and out2["unchanged"] == 1, out2
        assert out2["batches"] == 0, out2  # resume: nothing sent this run
        assert len(calls) - before == out["batches"]  # still no new Groq calls
    print("AI17 SENTENCE PIPELINE TESTS PASSED")


if __name__ == "__main__":
    main()
