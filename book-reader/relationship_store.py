"""AI17 phase 4b: merge duplicate components and save checked ones as notes.

Duplicates (same kind + normalized text) merge into one entry with a count and
every occurrence location. One note per heading: definitions and purpose become note fields,
attributes/relationships map onto the note schema, everything stays unverified
with its sources attached. Rerunning with the same components changes nothing.
"""

from datetime import date

import notes


def _norm(text: str) -> str:
    return " ".join(text.casefold().split())


def _merge(records, by_id) -> list[dict]:
    """One entry per statement. `count` counts instances; `occurrences` lists every
    distinct location (sentence id + page) in first-seen order, so a statement seen
    9 times records all 9 places while staying a single entry."""
    merged, order = {}, []
    for rec in records:
        for comp in rec["components"]:
            key = (comp["kind"], _norm(comp["text"]))
            if key not in merged:
                merged[key] = {"kind": comp["kind"], "text": comp["text"], "count": 0,
                               "sentence_ids": [], "first_id": comp["sentence_ids"][0],
                               "occurrences": []}
                order.append(key)
            entry = merged[key]
            entry["count"] += 1
            for sid in comp["sentence_ids"]:
                if sid not in entry["sentence_ids"]:
                    entry["sentence_ids"].append(sid)
                if all(o["id"] != sid for o in entry["occurrences"]):
                    entry["occurrences"].append({"id": sid, "page": by_id[sid]["page"]})
    return [merged[k] for k in order]


def save_components(records, items, root=None, subject=None):
    """Save checked components under data/notes/<subject>/<heading>/.
    Returns {"saved", "unchanged", "skipped", "merged"} counts."""
    by_id = {i["id"]: i for i in items}
    subject = subject or (items[0]["book"].split()[0] if items else "general")
    merged = _merge(records, by_id)
    by_heading = {}
    for entry in merged:
        src = by_id[entry["first_id"]]
        heading = src["heading"] or src["chapter"] or "General"
        by_heading.setdefault(heading, []).append(entry)

    summary = {"saved": 0, "unchanged": 0, "skipped": 0, "merged": len(merged)}
    today = date.today().isoformat()
    for heading, comps in by_heading.items():
        definitions = [c["text"] for c in comps if c["kind"] == "definition"]
        definition = " ".join(definitions) or comps[0]["text"]
        first_src = by_id[comps[0]["first_id"]]
        note = {
            "name": heading,
            "definition": definition,
            "source": f"{first_src['book']} p.{first_src['page']}",
            "purpose": " ".join(c["text"] for c in comps if c["kind"] == "purpose"),
            "verified": False,
            "date": today,
            "attributes": [{"name": c["text"], "behaviours": []}
                           for c in comps if c["kind"] == "attribute"],
            "relationships": [c["text"] for c in comps if c["kind"] in ("relationship", "behaviour")],
            "ai17_components": comps,
        }
        path = [subject, heading]
        existing = notes.load_note(path, root)
        if existing and existing.get("ai17_components") == comps:
            summary["unchanged"] += 1
            continue
        notes.save_note(path, note, root)
        summary["saved"] += 1
    return summary
