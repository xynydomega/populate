"""AI17 phase 3: send grouped sentences to Groq to name their components.

Every group reaches Groq (MiniLM groups; it never discards). Output is unverified:
each component keeps the original source sentences it cites. Progress is saved as
JSONL so a rerun resumes instead of re-calling. Memory (notes) is untouched here;
checking and saving live in phase 4.
"""

import hashlib
import json
import re
from pathlib import Path

KINDS = ("subject", "concept", "aspect", "attribute", "behaviour",
         "purpose", "relationship", "definition", "fact")

DEFAULT_PROGRESS = Path(__file__).parent / "data" / "ai17_progress.jsonl"


def group_key(group: list[dict]) -> str:
    return hashlib.sha1("|".join(i["id"] for i in group).encode("utf-8")).hexdigest()[:16]


def _prompt(group: list[dict]) -> str:
    lines = [
        "Extract study-note components from these textbook sentences.",
        "For each component give: kind (one of " + ", ".join(KINDS) + "), text "
        "(short, staying close to the sentences), sentence_ids (ids of the sentences that state it).",
        'Return ONLY JSON: {"components": [{"kind": "...", "text": "...", "sentence_ids": ["..."]}]}',
        "",
        "Sentences:",
    ]
    lines += [f"[{i['id']}] {i['text']}" for i in group]
    return "\n".join(lines)


def _parse(reply: str) -> list[dict]:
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


def _default_call(message: str, context: str = "") -> dict:
    import call  # lazy: groq_client raises at import without GROQ_API_KEY

    return call.call_groq(message, context)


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


def componentialise(groups, call_fn=None, progress_path=DEFAULT_PROGRESS, prompt_fn=None):
    """One Groq call per group. Returns one record per group, in order:
    {"key", "components": [{"kind", "text", "sentence_ids", "sources"}]}.
    Components citing only unknown sentence ids are dropped; sources keep the
    original sentences (unverified). prompt_fn(group) -> prompt text overrides
    the default instructions (phase 5 refinement)."""
    call_fn = call_fn or _default_call
    done = _load_done(progress_path)
    results = []
    for group in groups:
        key = group_key(group)
        if key in done:
            results.append(done[key])
            continue
        by_id = {i["id"]: i for i in group}
        context = f"Book: {group[0]['book']}. Chapter: {group[0]['chapter']}." if group else ""
        reply = call_fn(prompt_fn(group) if prompt_fn else _prompt(group), context).get("reply", "")
        components = []
        for c in _parse(reply):
            ids = [s for s in c["sentence_ids"] if s in by_id]
            if not ids:
                continue
            components.append({**c, "sentence_ids": ids,
                               "sources": [{"id": s, "text": by_id[s]["text"],
                                            "page": by_id[s]["page"]} for s in ids]})
        record = {"key": key, "components": components}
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
    genuinely new/changed components are saved. Returns a summary dict."""
    import relationship_detector as detector
    import relationship_store
    import relationship_validator
    import sentence_parser

    items = sentence_parser.parse_chapter(book, chapter_index)
    groups = detector.group_items(items, embed, threshold)
    records = componentialise(groups, call_fn, progress_path, prompt_fn=prompt_fn)
    good, problems = relationship_validator.check_components(records, items)
    summary = relationship_store.save_components(good, items, root=root, subject=subject)
    return {"items": len(items), "groups": len(groups),
            "components": sum(len(r["components"]) for r in records),
            "accepted": sum(len(r["components"]) for r in good),
            "rejected": len(problems), **summary}
