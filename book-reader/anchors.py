"""AI19 anchors: trace memory components back to exact source fragments.

Phase 1 (book anchors): save one anchor per placed component occurrence.
Stored as JSONL under data/notes/_anchors/anchors.jsonl. Idempotent.
"""

import hashlib
import json
import re
from pathlib import Path

import notes

ANCHORS_DIR = "notes/_anchors"
ANCHORS_FILE = "anchors.jsonl"


def _root(root: Path | None) -> Path:
    # root is the notes root (data/notes) in existing code
    base = root or notes.NOTES_DIR
    return base / "_anchors"


def _anchor_path(root: Path | None) -> Path:
    return _root(root) / ANCHORS_FILE


def _norm(text: str) -> str:
    return " ".join(str(text).casefold().split())


def _span(sentence: str, component_text: str) -> tuple[int, int]:
    hay = str(sentence)
    needle = str(component_text).strip()
    if not needle:
        return 0, len(hay)
    low_hay = hay.casefold()
    low_needle = needle.casefold()
    idx = low_hay.find(low_needle)
    if idx >= 0:
        return idx, idx + len(needle)
    # fallback: try first number/token match; else whole sentence
    m = re.search(re.escape(low_needle[:40]), low_hay)
    if m:
        return m.start(), min(len(hay), m.start() + len(needle))
    return 0, len(hay)


def _anchor_id(note_path: list[str], kind: str, text: str, sentence_id: str) -> str:
    raw = "|".join(["/".join(note_path), kind, _norm(text), str(sentence_id)])
    return hashlib.sha1(raw.encode("utf-8")).hexdigest()[:16]


def load_anchors(root: Path | None = None) -> list[dict]:
    path = _anchor_path(root)
    if not path.exists():
        return []
    out = []
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            rec = json.loads(line)
        except ValueError:
            continue
        if isinstance(rec, dict) and rec.get("anchor_id"):
            out.append(rec)
    return out


def _load_keys(path: Path) -> set[str]:
    keys = set()
    if not path.exists():
        return keys
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            rec = json.loads(line)
        except ValueError:
            continue
        aid = rec.get("anchor_id")
        if isinstance(aid, str):
            keys.add(aid)
    return keys


def anchors_for_note(note_path: list[str], root: Path | None = None) -> list[dict]:
    """Return anchors for a note path. Reject missing/unknown note."""
    note = notes.load_note(note_path, root)
    if note is None:
        raise ValueError(f"note not found: {'/'.join(note_path)}")
    want = [str(p) for p in note_path]
    return [r for r in load_anchors(root) if r.get("note_path") == want]


def notes_for_fragment(fragment_id: str, root: Path | None = None) -> list[dict]:
    """Return anchor records pointing to a fragment id. Reject unknown.

    Matches book sentence_id or chat turn fragment id (turn_id/message id).
    """
    fid = str(fragment_id)
    matches = []
    for r in load_anchors(root):
        frag = r.get("fragment") or {}
        if str(frag.get("sentence_id")) == fid or str(frag.get("turn_fragment_id")) == fid:
            matches.append(r)
    if not matches:
        raise ValueError(f"fragment not found: {fid}")
    return matches


def record_chat_anchor(note_path: list[str], turn_id, message_role: str, message_text: str,
                       component_kind: str, component_text: str, root: Path | None = None,
                       chat_id: str | None = None) -> int:
    """Phase 3: anchor a note component to an exact chat-message fragment. Idempotent."""
    path = _anchor_path(root)
    path.parent.mkdir(parents=True, exist_ok=True)
    seen = _load_keys(path)
    start, end = _span(message_text, component_text)
    turn_fragment_id = f"chat:{chat_id or 'unknown'}:{turn_id}:{message_role}"
    aid = _anchor_id(note_path, component_kind, component_text, turn_fragment_id)
    if aid in seen:
        return 0
    rec = {
        "anchor_id": aid,
        "note_path": list(note_path),
        "component_kind": component_kind,
        "component_text": component_text,
        "fragment": {
            "type": "chat",
            "chat_id": chat_id,
            "turn_id": turn_id,
            "message_role": message_role,
            "turn_fragment_id": turn_fragment_id,
            "text": str(message_text),
            "start": start,
            "end": end,
        },
    }
    with path.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(rec, ensure_ascii=False) + "\n")
    return 1


def record_anchors(note_path: list[str], components: list[dict], by_id: dict, root: Path | None = None) -> int:
    """Append anchor records for components. Returns number of new anchors written."""
    path = _anchor_path(root)
    path.parent.mkdir(parents=True, exist_ok=True)
    seen = _load_keys(path)
    new = []
    for comp in components:
        kind = comp.get("kind", "")
        text = comp.get("text", "")
        for occ in comp.get("occurrences", []) or []:
            sid = occ.get("id")
            src = by_id.get(sid, {})
            sentence_text = src.get("text", "")
            start, end = _span(sentence_text, text)
            aid = _anchor_id(note_path, kind, text, str(sid))
            if aid in seen:
                continue
            seen.add(aid)
            new.append({
                "anchor_id": aid,
                "note_path": list(note_path),
                "component_kind": kind,
                "component_text": text,
                "fragment": {
                    "book": src.get("book"),
                    "chapter": src.get("chapter"),
                    "page": occ.get("page", src.get("page")),
                    "sentence_id": str(sid),
                    "text": sentence_text,
                    "start": start,
                    "end": end,
                },
            })
    if not new:
        return 0
    with path.open("a", encoding="utf-8") as fh:
        for rec in new:
            fh.write(json.dumps(rec, ensure_ascii=False) + "\n")
    return len(new)
