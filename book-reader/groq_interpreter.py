"""AI17 phase 3: send sentences to Groq to name their components.

MiniLM groups related sentences; groups are split into batches of <=5 so Groq
always sees sentences that belong together. Memory folders are checked first: a
batch whose ids are all already saved in notes is skipped, a batch found in the
progress file is replayed without a call. Progress is written only after a
successful call, so a failed batch is retried on the next run.
"""

import hashlib
import json
import re
from pathlib import Path

import notes
from call import call_groq

KINDS = ("subject", "concept", "aspect", "attribute", "behaviour",
         "purpose", "relationship", "definition", "fact")

DEFAULT_PROGRESS = Path(__file__).parent / "data" / "ai17_progress.jsonl"


def _norm_name(name: str) -> str:
    return "-".join(re.findall(r"\w+", str(name).casefold()))


def _load_done(progress_path: Path) -> dict:
    done = {}
    if progress_path and progress_path.exists():
        for line in progress_path.read_text(encoding="utf-8").splitlines():
            try:
                record = json.loads(line)
            except ValueError:
                continue
            if isinstance(record, dict) and record.get("key"):
                done[record["key"]] = record
    return done


def batch_groups(groups, batch_size: int = 5) -> list[list[dict]]:
    """Split MiniLM groups into chunks of at most batch_size items, order kept."""
    batches = []
    for group in groups:
        for i in range(0, len(group), batch_size):
            chunk = group[i:i + batch_size]
            if chunk:
                batches.append(chunk)
    return batches


def _done_ids(root: Path | None = None) -> set:
    """Sentence ids already saved in any note's ai17_components (ids + occurrences)."""
    root = root or Path(__file__).parent / "data" / "notes"
    done = set()
    for entry in notes.build_index(root):
        for comp in entry["note"].get("ai17_components") or []:
            for sid in comp.get("sentence_ids") or []:
                done.add(sid)
            for occ in comp.get("occurrences") or []:
                if isinstance(occ, dict) and occ.get("id"):
                    done.add(occ["id"])
    return done


def _prev_text(items: list[dict], first_id: str) -> str | None:
    for n, item in enumerate(items):
        if item["id"] == first_id:
            return items[n - 1]["text"] if n else None
    return None


def _make_prompt(batch_items: list[dict], prev: str | None = None) -> str:
    lines = [
        "Extract study-note components from these textbook sentences.",
        "For each component give: kind (one of " + ", ".join(KINDS) + "), text "
        "(short, staying close to the sentences), sentence_ids (ids of the sentences that state it).",
        'Return ONLY JSON: {"components": [{"kind": "...", "text": "...", "sentence_ids": ["..."]}]}',
        "",
        "Sentences:",
    ]
    if prev:
        lines.append(f"[PREVIOUS SENTENCE] {prev}")
    for item in batch_items:
        lines.append(f"[{item['id']}] {item['text']}")
    return "\n".join(lines)


def _parse_reply(reply: str) -> list[dict]:
    """Parse Groq JSON reply into components."""
    text = re.sub(r"```(?:json)?|```", "", reply).strip()
    start, end = text.find("{"), text.rfind("}")
    if start < 0 or end < start:
        raise ValueError(f"no JSON object in Groq reply: {reply[:200]!r}")
    data = json.loads(text[start:end + 1])
    components = data.get("components") if isinstance(data, dict) else None
    if not isinstance(components, list):
        raise ValueError(f"Groq reply has no components list: {reply[:200]!r}")
    valid = []
    for c in components:
        if not isinstance(c, dict):
            continue
        kind, ctext, ids = c.get("kind"), c.get("text"), c.get("sentence_ids")
        if kind in KINDS and isinstance(ctext, str) and ctext.strip() and isinstance(ids, list):
            valid.append({"kind": kind, "text": ctext.strip(),
                          "sentence_ids": [str(s) for s in ids]})
    return valid


def componentialise(groups, items, call_fn=None, progress_path=DEFAULT_PROGRESS,
                    root: Path | None = None, batch_size: int = 5, prompt_fn=None):
    """Componentialise MiniLM groups in batches of at most batch_size items.

    Per batch: replay from the progress file if its key is there; skip Groq
    when every id is already saved in notes; otherwise call Groq with the real
    `[id] text` lines. Only components citing ids inside the batch are kept
    (each carries its sources), and progress is written only after a successful
    call. Returns the record list.
    """
    call_fn = call_fn or call_groq
    root = root or Path(__file__).parent / "data" / "notes"
    done = _load_done(progress_path)
    saved_ids = _done_ids(root)
    by_id = {i["id"]: i for i in items}

    results = []
    for batch in batch_groups(groups, batch_size):
        ids = [i["id"] for i in batch]
        key = hashlib.sha1("|".join(ids).encode("utf-8")).hexdigest()[:16]
        if key in done:
            results.append(done[key])
            continue
        if all(sid in saved_ids for sid in ids):
            continue  # notes already cover this batch
        prompt = prompt_fn(batch) if prompt_fn else _make_prompt(batch, _prev_text(items, ids[0]))
        try:
            context = f"Book: {batch[0].get('book', 'unknown')}"
            if batch[0].get("chapter"):
                context += f" — {batch[0]['chapter']}"
            reply = call_fn(prompt, context=context)
            components = _parse_reply(reply.get("reply", ""))
        except Exception as e:
            print(f"Groq call failed for batch {key}: {e}")  # no write — retried next run
            continue
        batch_ids = set(ids)
        kept = []
        for comp in components:
            comp["sentence_ids"] = [s for s in comp["sentence_ids"] if s in batch_ids]
            if not comp["sentence_ids"]:
                continue
            comp["sources"] = [{"id": s, "text": by_id[s]["text"], "page": by_id[s]["page"]}
                               for s in comp["sentence_ids"] if s in by_id]
            kept.append(comp)
        record = {"key": key, "sentence_ids": ids, "components": kept}
        if progress_path:
            progress_path.parent.mkdir(parents=True, exist_ok=True)
            with progress_path.open("a", encoding="utf-8") as fh:
                fh.write(json.dumps(record, ensure_ascii=False) + "\n")
        results.append(record)
    return results


def run_unit(book, chapter_index, embed=None, call_fn=None, progress_path=DEFAULT_PROGRESS,
             root=None, subject=None, threshold=0.35, prompt_fn=None):
    """AI17 phase 5: rerun one unit end-to-end (parse -> group -> Groq -> check -> save).

    Tune grouping with `threshold`/`embed` and instructions with `prompt_fn`, then
    rerun the same unit: Groq progress resumes and the store is idempotent, so only
    genuinely new/changed components are saved. `groups` is the MiniLM group count,
    `batches` how many Groq calls this run made. Returns a summary dict."""
    import relationship_detector as detector
    import relationship_store
    import relationship_validator
    import sentence_parser

    items = sentence_parser.parse_chapter(book, chapter_index)
    groups = detector.group_items(items, embed, threshold)

    calls = {"n": 0}
    base_call = call_fn or call_groq

    def counting_call(prompt, context=""):
        calls["n"] += 1
        return base_call(prompt, context=context)

    records = componentialise(groups, items, call_fn=counting_call,
                              progress_path=progress_path, root=root,
                              batch_size=5, prompt_fn=prompt_fn)

    good, problems = relationship_validator.check_components(records, items)
    summary = relationship_store.save_components(good, items, root=root, subject=subject)

    return {"items": len(items), "groups": len(groups), "batches": calls["n"],
            "components": sum(len(r["components"]) for r in records),
            "accepted": sum(len(r["components"]) for r in good),
            "rejected": len(problems), **summary}
