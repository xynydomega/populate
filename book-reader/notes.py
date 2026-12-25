"""Qwen's memory: a checkable note tree (QM1).

data/notes/<subject>/<concept>/concept.json
data/notes/<subject>/<concept>/<aspect>/concept.json   (any depth)
"""

import json
import re
from datetime import date
from pathlib import Path

NOTES_DIR = Path(__file__).parent / "data" / "notes"
NOTE_FILE = "concept.json"
_RESERVED = {"con", "prn", "aux", "nul", *(f"com{i}" for i in range(10)), *(f"lpt{i}" for i in range(10))}


def _slug(name: str) -> str:
    slug = re.sub(r"[^\w]+", "-", str(name).casefold()).strip("-")
    if not slug:
        raise ValueError(f"Unusable name: {name!r}")
    return f"_{slug}" if slug in _RESERVED else slug


def _folder(path: list[str], root: Path) -> Path:
    if len(path) < 2:
        raise ValueError("Path needs a subject and a concept")
    return root.joinpath(*(_slug(p) for p in path))


def validate(note: dict) -> list[str]:
    """Return a list of problems; empty means the note is good."""
    if not isinstance(note, dict):
        return ["note must be an object"]
    errors = []
    for key in ("name", "definition", "source"):
        if not isinstance(note.get(key), str) or not note[key].strip():
            errors.append(f"{key} is required")
    if not isinstance(note.get("purpose"), str):
        errors.append("purpose must be text")
    if not isinstance(note.get("verified"), bool):
        errors.append("verified must be true or false")
    try:
        date.fromisoformat(note.get("date"))
    except (TypeError, ValueError):
        errors.append("date must be YYYY-MM-DD")

    def texts(value):
        return isinstance(value, list) and all(isinstance(v, str) for v in value)

    attributes = note.get("attributes")
    if not isinstance(attributes, list) or not all(
        isinstance(a, dict) and isinstance(a.get("name"), str) and a["name"].strip() and texts(a.get("behaviours"))
        for a in attributes
    ):
        errors.append("attributes must be a list of {name, behaviours}")
    if not texts(note.get("relationships")):
        errors.append("relationships must be a list of text")
    return errors


def save_note(path: list[str], note: dict, root: Path | None = None) -> Path:
    """Save a note at [subject, concept, aspect...]. Aspects need their parent first."""
    root = root or NOTES_DIR
    errors = validate(note)
    if errors:
        raise ValueError("; ".join(errors))
    folder = _folder(path, root)
    if _slug(note["name"]) != folder.name:
        raise ValueError("Note name must match the last part of the path")
    if len(path) > 2 and not (folder.parent / NOTE_FILE).exists():
        raise ValueError("Parent concept does not exist")
    target = folder / NOTE_FILE
    if target.exists():
        old = json.loads(target.read_text(encoding="utf-8"))["name"]
        if old.casefold() != note["name"].casefold():
            raise ValueError(f"Folder already holds a different concept: {old}")
    folder.mkdir(parents=True, exist_ok=True)
    tmp = target.with_suffix(".tmp")
    tmp.write_text(json.dumps(note, indent=2, ensure_ascii=False), encoding="utf-8")
    tmp.replace(target)
    return target


def load_note(path: list[str], root: Path | None = None) -> dict | None:
    target = _folder(path, root or NOTES_DIR) / NOTE_FILE
    if not target.exists():
        return None
    note = json.loads(target.read_text(encoding="utf-8"))
    return None if validate(note) else note


def build_index(root: Path | None = None) -> list[dict]:
    """Every good note with its folder path. Broken files are skipped."""
    root = root or NOTES_DIR
    index = []
    for file in sorted(root.rglob(NOTE_FILE)):
        rel_parts = file.parent.relative_to(root).parts
        if rel_parts and rel_parts[0] in ("sessions", "conversations"):
            continue  # saved chat turns are records, not searchable concepts
        try:
            note = json.loads(file.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        if not validate(note):
            index.append({"name": note["name"], "path": list(file.parent.relative_to(root).parts), "note": note})
    return index


def _words(text: str) -> str:
    return " " + " ".join(re.findall(r"\w+", text.casefold())) + " "


def search(query: str, root: Path | None = None) -> list[dict]:
    """Notes whose name appears as whole words in the query, longest name first."""
    words = _words(query)
    hits = [e for e in build_index(root) if _words(e["name"]) in words]
    return sorted(hits, key=lambda e: len(e["name"]), reverse=True)
