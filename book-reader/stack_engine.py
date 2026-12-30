"""AI20 stack engine: assemble a working memory stack from notes + anchors.

Phase 1 (AI20.1): build_stack — read-only retrieval.
Later phases: merge, contradictions, revisions (see AI20-stack-engine_plan.md).
"""

from datetime import datetime, timezone
import re

import anchors
import notes


def _iso_now() -> str:
    return datetime.now(timezone.utc).isoformat()


def _norm(s: str) -> str:
    return " ".join(re.findall(r"\w+", str(s).casefold()))


def _entry_from_note(index_item: dict, root) -> dict:
    path = list(index_item["path"])
    note = index_item.get("note") or notes.load_note(path, root) or {}
    note_anchors = _anchors_for_path(path, root)
    is_aspect = len(path) > 2
    aspect_path = path[2:] if is_aspect else []
    return {
        "concept_path": path,
        "note_path": "/".join(path),
        "is_aspect": is_aspect,
        "aspect_path": aspect_path,
        "definition": note.get("definition", ""),
        "attributes": list(note.get("attributes") or []),
        "behaviours": _all_behaviours(note),
        "purpose": note.get("purpose", ""),
        "relationships": list(note.get("relationships") or []),
        "anchors": list(note_anchors),
        "verified": bool(note.get("verified", False)),
    }


def _anchors_for_path(path: list[str], root) -> list[dict]:
    """Anchors for a folder path; matches display paths (AI19) case/slug-insensitively."""
    want = _norm("/".join(str(p) for p in path))
    out = []
    for rec in anchors.load_anchors(root):
        np = rec.get("note_path") or []
        if _norm("/".join(str(p) for p in np)) == want:
            out.append(rec)
    return out


def _all_behaviours(note: dict) -> list[str]:
    out = []
    for attr in note.get("attributes") or []:
        for b in attr.get("behaviours") or []:
            if isinstance(b, str) and b and b not in out:
                out.append(b)
    return out


def build_stack(root=None, subject: str | None = None, concept: str | None = None) -> dict:
    """AI20.1 — retrieve matching notes and their anchors into a stack object.

    root: notes root (default notes.NOTES_DIR).
    subject/concept: optional path filters (case-insensitive folder name match).
    Pure read: never writes. Secrets are not part of the notes index.
    """
    base = root or notes.NOTES_DIR
    index = notes.build_index(base)

    entries = []
    for item in index:
        path = item["path"]
        if len(path) < 2:
            continue
        if subject is not None and _norm(path[0]) != _norm(subject):
            continue
        if concept is not None:
            # concept matches any path segment after the subject (concept or aspect)
            if not any(_norm(p) == _norm(concept) for p in path[1:]):
                continue
        entries.append(_entry_from_note(item, base))

    return {
        "stack_id": f"stack-{datetime.now(timezone.utc).strftime('%Y%m%d%H%M%S%f')}",
        "built_at": _iso_now(),
        "query": {"subject": subject, "concept": concept},
        "entries": entries,
        "relationships": _aggregate_relationships(entries),
        "contradictions": [],
        "revisions": [{"rev": 1, "at": _iso_now(), "change": "created"}],
        "meta": {
            "notes_loaded": len(entries),
            "anchors_loaded": sum(len(e["anchors"]) for e in entries),
        },
    }


def _aggregate_relationships(entries: list[dict]) -> list[dict]:
    seen = set()
    out = []
    for e in entries:
        for rel in e.get("relationships") or []:
            key = (e["note_path"], str(rel))
            if key in seen:
                continue
            seen.add(key)
            out.append({
                "from": e["note_path"],
                "type": "text",
                "to": str(rel),
                "source": e["note_path"],
            })
    return out


def _norm_path(path: list[str]) -> list[str]:
    return [_norm(str(p)) for p in path]


def _find_entry(stack: dict, concept_path: list[str]) -> dict | None:
    want = _norm_path(concept_path)
    for e in stack["entries"]:
        if _norm_path(e["concept_path"]) == want:
            return e
    return None


def _attr_names(entry: dict) -> set[str]:
    return {a.get("name") for a in (entry.get("attributes") or []) if a.get("name")}


def merge_entry(stack: dict, contribution: dict) -> dict:
    """AI20.2–4 — merge a contribution into the stack by normalised concept path.

    Exact path match wins (deterministic). New attributes/behaviours append
    without dropping old text; existing anchors are preserved and unioned;
    relationships aggregate with (from, type, to) de-duplication.
    Returns {"action": "added"|"merged", "entry": ..., "stack_id": ...}.
    """
    cpath = list(contribution.get("concept_path") or [])
    entry = _find_entry(stack, cpath)
    if entry is None:
        entry = {
            "concept_path": cpath,
            "note_path": "/".join(notes._slug(p) for p in cpath),
            "definition": contribution.get("definition", ""),
            "attributes": [dict(a) for a in (contribution.get("attributes") or [])],
            "behaviours": list(contribution.get("behaviours") or []),
            "purpose": contribution.get("purpose", ""),
            "relationships": list(contribution.get("relationships") or []),
            "anchors": [dict(a) for a in (contribution.get("anchors") or [])],
            "verified": bool(contribution.get("verified", False)),
        }
        stack["entries"].append(entry)
        _refresh_meta(stack)
        return {"action": "added", "entry": entry, "stack_id": stack["stack_id"]}

    changed = False

    defn = (contribution.get("definition") or "").strip()
    if defn and not (entry.get("definition") or "").strip():
        entry["definition"] = defn
        changed = True

    known_attrs = _attr_names(entry)
    for a in (contribution.get("attributes") or []):
        name = a.get("name")
        if name and name not in known_attrs:
            entry["attributes"].append(dict(a))
            known_attrs.add(name)
            changed = True
        elif name:
            for old_a in entry["attributes"]:
                if old_a.get("name") == name:
                    old_b = set(old_a.get("behaviours") or [])
                    for b in (a.get("behaviours") or []):
                        if b and b not in old_b:
                            old_a.setdefault("behaviours", []).append(b)
                            old_b.add(b)
                            changed = True
                    break

    known_behavs = set(entry.get("behaviours") or [])
    for b in (contribution.get("behaviours") or []):
        if b and b not in known_behavs:
            entry.setdefault("behaviours", []).append(b)
            known_behavs.add(b)
            changed = True

    purp = (contribution.get("purpose") or "").strip()
    if purp and not (entry.get("purpose") or "").strip():
        entry["purpose"] = purp
        changed = True

    known_rels = set(entry.get("relationships") or [])
    for rel in (contribution.get("relationships") or []):
        rel = str(rel)
        if rel and rel not in known_rels:
            entry.setdefault("relationships", []).append(rel)
            known_rels.add(rel)
            changed = True

    known_anchors = {a.get("anchor_id") for a in (entry.get("anchors") or []) if a.get("anchor_id")}
    for a in (contribution.get("anchors") or []):
        aid = a.get("anchor_id")
        if aid and aid not in known_anchors:
            entry.setdefault("anchors", []).append(dict(a))
            known_anchors.add(aid)
            changed = True

    _refresh_meta(stack)
    return {"action": "merged", "entry": entry, "changed": changed, "stack_id": stack["stack_id"]}


def _refresh_meta(stack: dict) -> None:
    stack["meta"]["notes_loaded"] = len(stack["entries"])
    stack["meta"]["anchors_loaded"] = sum(len(e.get("anchors") or []) for e in stack["entries"])

# ============================================================
# AI20 PHASE 3 — CONTRADICTIONS AND REVISIONS
# ============================================================

import copy
import hashlib
import json
import os
import tempfile
from pathlib import Path


def _p3_norm(value):
    """Comparison normalization; original strings remain untouched."""
    if not isinstance(value, str):
        return ""
    return " ".join(value.strip().casefold().split())


def _p3_path(entry):
    path = entry.get("concept_path") or []
    return tuple(_p3_norm(str(part)) for part in path)


def _p3_path_text(entry):
    path = entry.get("concept_path") or []
    return "/".join(str(part) for part in path)


def _p3_id(kind, path, left, right, attribute=""):
    values = sorted([_p3_norm(left), _p3_norm(right)])

    raw = json.dumps(
        {
            "kind": kind,
            "path": list(path),
            "attribute": _p3_norm(attribute),
            "values": values,
        },
        ensure_ascii=False,
        sort_keys=True,
    )

    return hashlib.sha256(raw.encode("utf-8")).hexdigest()


def _p3_polarity(value):
    """Conservative explicit negation detection."""
    text = _p3_norm(value)

    prefixes = (
        "does not ",
        "doesn't ",
        "do not ",
        "don't ",
        "is not ",
        "isn't ",
        "are not ",
        "aren't ",
        "cannot ",
        "can't ",
        "never ",
        "not ",
        "no ",
    )

    for prefix in prefixes:
        if text.startswith(prefix):
            return -1, text[len(prefix):].strip()

    return 1, text


def _p3_conflicting_behaviours(left, right):
    """
    Flag only explicit opposite statements.

    Different behaviours can coexist, so ordinary inequality
    alone is not sufficient to declare a contradiction.
    """
    lp, lb = _p3_polarity(left)
    rp, rb = _p3_polarity(right)

    return bool(lb and lb == rb and lp != rp)


def _p3_behaviours(attribute):
    return [
        item
        for item in (attribute.get("behaviours") or [])
        if isinstance(item, str) and item.strip()
    ]


def _p3_attributes(entry):
    return [
        item
        for item in (entry.get("attributes") or [])
        if isinstance(item, dict)
        and _p3_norm(item.get("name"))
    ]


def detect_contradictions(stack):
    """
    AI20.5

    Detect deterministic contradictions without modifying
    source notes or replacing original contribution text.

    Returns the complete contradiction list.
    Repeated calls are idempotent.
    """
    if not isinstance(stack, dict):
        raise TypeError("stack must be a dictionary")

    entries = stack.get("entries") or []

    existing = stack.setdefault("contradictions", [])

    if not isinstance(existing, list):
        raise TypeError("contradictions must be a list")

    seen = {
        row.get("id")
        for row in existing
        if isinstance(row, dict) and row.get("id")
    }

    def add(kind, entry, left, right, attribute=""):
        path = _p3_path(entry)

        identifier = _p3_id(
            kind,
            path,
            left,
            right,
            attribute,
        )

        if identifier in seen:
            return

        seen.add(identifier)

        existing.append({
            "id": identifier,
            "kind": kind,
            "left": left,
            "right": right,
            "attribute": attribute,
            "entry_paths": [_p3_path_text(entry)],
        })

    # Compare separate contributions for the same concept.
    for i, left_entry in enumerate(entries):
        for right_entry in entries[i + 1:]:

            if _p3_path(left_entry) != _p3_path(right_entry):
                continue

            left_def = left_entry.get("definition") or ""
            right_def = right_entry.get("definition") or ""

            if (
                _p3_norm(left_def)
                and _p3_norm(right_def)
                and _p3_norm(left_def) != _p3_norm(right_def)
            ):
                add(
                    "definition",
                    left_entry,
                    left_def,
                    right_def,
                )

            left_attrs = _p3_attributes(left_entry)
            right_attrs = _p3_attributes(right_entry)

            for la in left_attrs:
                for ra in right_attrs:

                    if _p3_norm(la["name"]) != _p3_norm(ra["name"]):
                        continue

                    for lb in _p3_behaviours(la):
                        for rb in _p3_behaviours(ra):

                            if _p3_conflicting_behaviours(lb, rb):
                                add(
                                    "behaviour",
                                    left_entry,
                                    lb,
                                    rb,
                                    la["name"],
                                )

            for lb in left_entry.get("behaviours") or []:
                for rb in right_entry.get("behaviours") or []:

                    if (
                        isinstance(lb, str)
                        and isinstance(rb, str)
                        and _p3_conflicting_behaviours(lb, rb)
                    ):
                        add(
                            "behaviour",
                            left_entry,
                            lb,
                            rb,
                        )

    # Compare behaviours already accumulated within an entry.
    for entry in entries:

        for attr in _p3_attributes(entry):
            behaviours = _p3_behaviours(attr)

            for i, left in enumerate(behaviours):
                for right in behaviours[i + 1:]:

                    if _p3_conflicting_behaviours(left, right):
                        add(
                            "behaviour",
                            entry,
                            left,
                            right,
                            attr["name"],
                        )

        behaviours = [
            item
            for item in (entry.get("behaviours") or [])
            if isinstance(item, str) and item.strip()
        ]

        for i, left in enumerate(behaviours):
            for right in behaviours[i + 1:]:

                if _p3_conflicting_behaviours(left, right):
                    add(
                        "behaviour",
                        entry,
                        left,
                        right,
                    )

    return existing


def _p3_snapshot_path(root, stack_id):
    """
    Restrict persistence to one JSON file directly under
    the stack storage directory.
    """
    if not isinstance(stack_id, str):
        raise ValueError("stack_id must be a string")

    if not re.fullmatch(r"[A-Za-z0-9_-]{1,128}", stack_id):
        raise ValueError("Invalid stack_id")

    base = Path(root) if root is not None else Path(notes.NOTES_DIR)

    directory = base / "_stacks"

    if directory.is_symlink():
        raise ValueError("_stacks cannot be a symbolic link")

    directory.mkdir(parents=True, exist_ok=True)

    if directory.is_symlink():
        raise ValueError("_stacks cannot be a symbolic link")

    target = directory / f"{stack_id}.json"

    if target.is_symlink():
        raise ValueError("Snapshot cannot be a symbolic link")

    return target


def _p3_write_snapshot(root, stack):
    """Write complete JSON through a temporary file and replace."""
    target = _p3_snapshot_path(root, stack["stack_id"])

    payload = json.dumps(
        stack,
        ensure_ascii=False,
        indent=2,
        sort_keys=True,
    )

    temporary = None

    try:
        with tempfile.NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            dir=target.parent,
            prefix=".stack-",
            suffix=".tmp",
            delete=False,
        ) as handle:
            temporary = Path(handle.name)
            handle.write(payload)
            handle.write("\n")
            handle.flush()
            os.fsync(handle.fileno())

        if target.is_symlink():
            raise ValueError("Snapshot cannot be a symbolic link")

        os.replace(temporary, target)
        temporary = None

    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)

    return target


def record_revision(stack, change, root=None):
    """
    AI20.6

    Append an ordered UTC revision.

    root=None:
        In-memory revision only.

    root=<notes directory>:
        Persist complete stack under root/_stacks.

    The same consecutive change is idempotent.
    """
    if not isinstance(stack, dict):
        raise TypeError("stack must be a dictionary")

    if not isinstance(change, str) or not change.strip():
        raise ValueError("change must be a non-empty string")

    revisions = stack.setdefault("revisions", [])

    if not isinstance(revisions, list):
        raise TypeError("revisions must be a list")

    # Validate snapshot destination before changing history.
    if root is not None:
        _p3_snapshot_path(root, stack.get("stack_id"))

    # Consecutive identical requests do not duplicate revisions.
    if revisions and revisions[-1].get("change") == change:
        if root is not None:
            _p3_write_snapshot(root, stack)
        return revisions[-1]

    previous = copy.deepcopy(revisions)

    next_revision = max(
        (
            row.get("rev", 0)
            for row in revisions
            if isinstance(row, dict)
            and isinstance(row.get("rev"), int)
        ),
        default=0,
    ) + 1

    revision = {
        "rev": next_revision,
        "at": _iso_now(),
        "change": change,
    }

    revisions.append(revision)

    try:
        if root is not None:
            _p3_write_snapshot(root, stack)
    except Exception:
        revisions[:] = previous
        raise

    return revision
