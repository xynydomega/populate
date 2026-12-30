"""AI17 phase 4b: merge duplicate components and save checked ones as notes.

Duplicates (same kind + normalized text) merge into one entry with a count and
every occurrence location. Saving is done by component_placer: definitions and purpose become note fields,
attributes/relationships map onto the note schema, everything stays unverified
with its sources attached. Rerunning with the same components changes nothing.
"""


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


def save_components(records, items, root=None, subject=None, embed=None):
    """Save checked components into the nested note tree (AI18).
    Returns {"saved", "unchanged", "skipped", "merged"} counts."""
    import component_placer  # imported here: the placer uses _merge from this module

    done = component_placer.place(records, items, root=root, subject=subject, embed=embed)
    return {"saved": done["created"] + done["updated"], "unchanged": done["unchanged"],
            "skipped": done["skipped"], "merged": len(_merge(records, {i["id"]: i for i in items}))}
