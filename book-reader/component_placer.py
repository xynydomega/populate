"""AI18 phases 1-2: place extracted components into note-tree folders.

Paths are [subject, concept, aspect, sub-aspect, ...]. A concept is a heading group.
An aspect component is a child note of the group it appears in; a heading with the
same name as that aspect becomes the same note, so chains can go to any depth.
Exact normalized-name matching decides placement; MiniLM similarity is only a hint.
"""

import re
from datetime import date

import anchors
import notes
import relationship_store

MAX_NAME_WORDS, MAX_NAME_CHARS = 8, 60  # longer aspect text is a statement, not a folder name


def _norm_name(name: str) -> str:
    return "-".join(re.findall(r"\w+", str(name).casefold()))


def _note_for(name, comps, first_src, today):
    definitions = [c["text"] for c in comps if c["kind"] == "definition"]
    return {
        "name": name,
        "definition": " ".join(definitions) or comps[0]["text"],
        "source": f"{first_src['book']} p.{first_src['page']}",
        "purpose": " ".join(c["text"] for c in comps if c["kind"] == "purpose"),
        "verified": False,
        "date": today,
        "attributes": [{"name": c["text"], "behaviours": []} for c in comps if c["kind"] == "attribute"],
        "relationships": [c["text"] for c in comps if c["kind"] in ("relationship", "behaviour")],
        "ai17_components": comps,
    }


def _combine(old_comps, new_comps):
    """Old entries plus new ones; the same statement keeps one entry with every location."""
    out = [dict(c) for c in old_comps]
    seen = {(c["kind"], relationship_store._norm(c["text"])): c for c in out}
    for new in new_comps:
        key = (new["kind"], relationship_store._norm(new["text"]))
        kept = seen.get(key)
        if kept is None:
            seen[key] = new
            out.append(new)
            continue
        kept["count"] = max(kept["count"], new["count"])
        kept["sentence_ids"] = list(dict.fromkeys(kept["sentence_ids"] + new["sentence_ids"]))
        known = {o["id"] for o in kept["occurrences"]}
        kept["occurrences"] = kept["occurrences"] + [o for o in new["occurrences"] if o["id"] not in known]
    return out


def _keep_hand_written(note, old):
    """A note made without AI17 keeps its own fields; new material is only added."""
    for field in ("definition", "source", "purpose"):
        note[field] = old[field] or note[field]
    for field in ("attributes", "relationships"):
        note[field] = old[field] + [v for v in note[field] if v not in old[field]]


def _hints(names, existing, embed, threshold):
    if not (embed and names and existing):
        return {}
    import numpy as np

    vectors = np.asarray(embed(existing + names), dtype=float)
    vectors /= np.clip(np.linalg.norm(vectors, axis=1, keepdims=True), 1e-9, None)
    found = {}
    for name, vector in zip(names, vectors[len(existing):]):
        scores = vectors[:len(existing)] @ vector
        best = int(scores.argmax())
        if scores[best] >= threshold:
            found[_norm_name(name)] = {"similar_to": existing[best], "score": round(float(scores[best]), 3)}
    return found


def place(records, items, root=None, subject=None, embed=None, hint_threshold=0.85):
    """Save components as nested notes, parents before children.

    Existing notes are refined, never replaced; verified notes are left alone.
    Returns {"created", "updated", "unchanged", "skipped", "matched", "hints", "aspects"} counts.
    """
    by_id = {i["id"]: i for i in items}
    subject = subject or (items[0]["book"].split()[0] if items else "general")

    names, groups, parent, aspect_entry = {}, {}, {}, {}
    for entry in relationship_store._merge(records, by_id):
        source = by_id[entry["first_id"]]
        heading = source["heading"] or source["chapter"] or "General"
        key = _norm_name(heading)
        if not key:
            continue
        names.setdefault(key, heading)
        groups.setdefault(key, []).append(entry)
        if entry["kind"] == "aspect":
            text = entry["text"].strip().rstrip(".")
            child = _norm_name(text)
            if child and child != key and len(text) <= MAX_NAME_CHARS and len(text.split()) <= MAX_NAME_WORDS:
                names.setdefault(child, text)
                parent.setdefault(child, key)
                aspect_entry.setdefault(child, entry)

    def chain(key):
        """Keys from the root concept down to `key`; a cycle stops the walk."""
        out = [key]
        while parent.get(out[0]) and parent[out[0]] not in out:
            out.insert(0, parent[out[0]])
        return out

    existing = {_norm_name(e["name"]): e["path"] for e in notes.build_index(root)
                if len(e["path"]) >= 2 and _norm_name(e["path"][0]) == _norm_name(subject)}
    old_names = [notes.load_note(path, root)["name"] for path in existing.values()]
    hints = _hints([names[k] for k in names if k not in existing and k not in parent],
                   old_names, embed, hint_threshold)

    today = date.today().isoformat()
    summary = {"created": 0, "updated": 0, "unchanged": 0, "skipped": 0, "matched": 0, "hints": len(hints), "aspects": 0}
    paths = {}
    for key in sorted(names, key=lambda k: len(chain(k))):  # parents first
        if key in existing:
            path = existing[key]
            summary["matched"] += 1
        else:
            above = chain(key)[:-1]
            base = paths.get(above[-1], [subject]) if above else [subject]
            path = base + [names[key]]
        paths[key] = path
        old = notes.load_note(path, root)
        comps = list(groups.get(key, []))
        if key in aspect_entry and aspect_entry[key] not in comps:
            if old and not comps:  # a bare aspect mention never overwrites a fuller note
                summary["unchanged"] += 1
                continue
            comps.append(aspect_entry[key])
        if old and old.get("verified"):
            summary["unchanged"] += 1
            continue
        if old:
            comps = _combine(old.get("ai17_components", []), comps)
        first = comps[0]["occurrences"][0]["id"]
        source = by_id.get(first) or {"book": items[0]["book"], "page": comps[0]["occurrences"][0]["page"]}
        note = _note_for(old["name"] if old else names[key], comps, source, today)
        if old and "ai17_components" not in old:
            _keep_hand_written(note, old)
        hint = hints.get(key) or (old or {}).get("possible_duplicate")
        if hint:
            note["possible_duplicate"] = hint
        if old and old.get("ai17_components") == note["ai17_components"] \
                and old.get("possible_duplicate") == note.get("possible_duplicate"):
            summary["unchanged"] += 1
            continue
        try:
            notes.save_note(path, note, root)
        except ValueError:  # missing parent, unusable name or folder taken
            summary["skipped"] += 1
            continue
        anchors.record_anchors(path, note.get("ai17_components", []), by_id, root)
        summary["updated" if old else "created"] += 1
        if key in parent and not old:
            summary["aspects"] += 1
    return summary
