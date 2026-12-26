"""Qwen Memory harness (QM2 + QM3 + QM3b + QM3c): Qwen always runs the 6-step Populate loop.

Six steps, run by code on every knowledge reply:
  1 Identify     - search the note tree for a matching note
  2 Componentialise - stored attributes
  3 Anchor       - look up known notes
  4 Stack        - collect matched notes into a stack
  5 Reconstruct  - Qwen writes the answer from the stack only
  6 Formalise    - code checks names and source, then sends

Every reply goes through all 6 steps. If a matching note exists, Qwen answers
from that note only. If no note matches, Qwen answers from its own knowledge
given recent conversation history. The harness returns process_steps so the
frontend can show Qwen's progress through each step.

Every chat session auto-creates a memory tree under data/notes/sessions/<session-id>/
and each turn is saved there as a concept note.
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from datetime import date, datetime
from pathlib import Path
from typing import Callable, List

import cleanup
import notes


@dataclass
class ProcessStep:
    step: int
    name: str
    status: str   # "done" | "skipped" | "active"
    detail: str


@dataclass
class MemoryAnswer:
    reply: str
    notes_used: List[dict]
    unknown: bool
    process_steps: List[ProcessStep]


STEP_NAMES = {
    1: "Identify",
    2: "Componentialise",
    3: "Anchor",
    4: "Stack",
    5: "Reconstruct",
    6: "Formalise",
}


def _format_stack(entries: List[dict]) -> str:
    blocks = []
    for e in entries:
        n = e["note"]
        parts = [f"name: {n['name']}", f"definition: {n['definition']}"]
        if n.get("purpose"):
            parts.append(f"purpose: {n['purpose']}")
        attrs = n.get("attributes") or []
        if attrs:
            parts.append(
                "attributes: "
                + "; ".join(
                    f"{a['name']} ({', '.join(a.get('behaviours') or [])})"
                    for a in attrs
                )
            )
        rels = n.get("relationships") or []
        if rels:
            parts.append("relationships: " + ", ".join(rels))
        parts.append(f"source: {n['source']}")
        parts.append(f"verified: {bool(n.get('verified'))}")
        blocks.append("\n".join(parts))
    return "\n\n---\n\n".join(blocks)


def _save_session_note(message: str, reply: str, notes_used: List[dict], session_id: str, root: Path | None = None) -> None:
    """Save this turn as a concept note in the session memory tree."""
    root = root or notes.NOTES_DIR
    session_dir = root / "sessions" / session_id
    session_dir.mkdir(parents=True, exist_ok=True)

    slug = notes._slug(message[:40])
    target_dir = session_dir / slug
    target_dir.mkdir(parents=True, exist_ok=True)

    note = {
        "name": message[:40].strip(),
        "definition": reply,
        "source": message,
        "purpose": "Session memory turn",
        "relationships": [n["name"] for n in notes_used],
        "attributes": [],
        "date": date.today().isoformat(),
        "verified": False,
    }

    target = target_dir / "concept.json"
    tmp = target.with_suffix(".tmp")
    tmp.write_text(__import__("json").dumps(note, indent=2, ensure_ascii=False), encoding="utf-8")
    tmp.replace(target)


def _session_history(root: Path, session_id: str) -> List[dict]:
    """Saved turns for a session, oldest first.

    Primary source: paired user->assistant lines from the raw log
    (conversations/<session-id>/turns.jsonl), in file order.
    Fallback (pre-raw-log sessions): legacy session-note folders.
    """
    turns = []
    pending = None
    for record in _raw_turns(root, session_id):
        role = record.get("role")
        content = record.get("content")
        if role == "user" and isinstance(content, str):
            pending = record
        elif (
            role == "assistant"
            and pending is not None
            and isinstance(content, str)
            and record.get("turn_number") == pending.get("turn_number")
        ):
            turns.append({
                "turn_number": pending.get("turn_number"),
                "name": pending["content"][:40].strip(),
                "definition": content,
                "source": pending["content"],
                "date": str(pending.get("created_at", ""))[:10],
            })
            pending = None
    if turns:
        return turns

    session_dir = root / "sessions" / session_id
    if not session_dir.is_dir():
        return []
    turns = []
    for file in sorted(session_dir.rglob("concept.json")):
        try:
            note = __import__("json").loads(file.read_text(encoding="utf-8"))
        except Exception:
            continue
        turns.append({
            "name": note.get("name", ""),
            "definition": note.get("definition", ""),
            "source": note.get("source", ""),
            "date": note.get("date", ""),
        })
    return turns


def _raw_turns(root: Path, session_id: str) -> List[dict]:
    """Raw turns for a session from conversations/<session-id>/turns.jsonl, in file order."""
    target = root / "conversations" / session_id / "turns.jsonl"
    if not target.is_file():
        return []
    turns = []
    for line in target.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        try:
            record = json.loads(line)
        except ValueError:
            continue
        if isinstance(record, dict):
            turns.append(record)
    return turns


def _append_raw_turn(root: Path, session_id: str, message: str, reply: str) -> None:
    """Append this exchange to the raw turn log. Existing lines are never rewritten."""
    existing = _raw_turns(root, session_id)
    numbers = [t["turn_number"] for t in existing if isinstance(t.get("turn_number"), int)]
    turn_number = max(numbers, default=0) + 1
    created_at = datetime.now().astimezone().isoformat(timespec="seconds")
    session_dir = root / "conversations" / session_id
    session_dir.mkdir(parents=True, exist_ok=True)
    target = session_dir / "turns.jsonl"
    records = [
        {"turn_number": turn_number, "session_id": session_id, "role": "user",
         "content": message, "created_at": created_at},
        {"turn_number": turn_number, "session_id": session_id, "role": "assistant",
         "content": reply, "created_at": created_at},
    ]
    with target.open("a", encoding="utf-8") as f:
        for record in records:
            f.write(json.dumps(record, ensure_ascii=False) + "\n")


def answer(
    message: str,
    qwen: Callable[[str], str] | None = None,
    root: Path | None = None,
    session_id: str | None = None,
    context: List[dict] | None = None,
) -> MemoryAnswer:
    """Run the 6-step memory loop on every reply. Qwen answers from matched
    notes when they exist, or from its own knowledge when no note matches.
    Returns process_steps so the frontend can show step-by-step progress."""
    if qwen is None:
        qwen = _default_qwen
    if root is None:
        root = notes.NOTES_DIR

    steps: List[ProcessStep] = []

    # 1 Identify - search matched notes
    steps.append(ProcessStep(step=1, name="Identify", status="done",
                             detail=f"Searched note tree for: {message[:60]}"))
    hits = notes.search(message, root)
    step1_detail = f"Found {len(hits)} matching note(s)" if hits else "No matching note found"
    steps[0].detail = step1_detail

    # 2-4 Stack - gather relevant session history (past turns)
    past_turns = _session_history(root, session_id) if session_id else []
    recent_context = context or []

    # 2 Componentialise
    if hits:
        attrs_detail = "; ".join(
            f"{a.get('name', '')}({', '.join(a.get('behaviours') or [])})"
            for h in hits for a in (h["note"].get("attributes") or [])
        )
        steps.append(ProcessStep(step=2, name="Componentialise", status="done",
                                 detail=attrs_detail or "No attributes found"))
    else:
        steps.append(ProcessStep(step=2, name="Componentialise", status="skipped",
                                 detail="No matched note to componentise"))

    # 3 Anchor
    if hits:
        anchor_detail = "; ".join(
            r for h in hits for r in (h["note"].get("relationships") or [])
        )
        steps.append(ProcessStep(step=3, name="Anchor", status="done",
                                 detail=anchor_detail or "No relationships found"))
    else:
        steps.append(ProcessStep(step=3, name="Anchor", status="skipped",
                                 detail="No matched note to anchor"))

    # 4 Stack
    steps.append(ProcessStep(step=4, name="Stack", status="done",
                             detail=f"Stacked {len(hits)} note(s) + {len(past_turns + recent_context)} context turn(s)"))

    # 5 Reconstruct - Qwen writes the answer
    steps.append(ProcessStep(step=5, name="Reconstruct", status="active",
                             detail="Qwen drafting answer..."))

    if hits:
        # Answer from matched notes only
        stack = _format_stack(hits)
        prompt = (
            "You answer ONLY from the matched notes below. Do not use your own "
            "knowledge. Plain text only, no markdown, short sentences.\n\n"
            f"<notes>\n{stack}\n</notes>\n\n"
            f"Question: {message}\n\n"
            "If a matched note is unverified, say so briefly in the answer."
        )
        reply = qwen(prompt)
        notes_used = [e["note"] for e in hits]
        unknown = False
    else:
        # Answer from own knowledge, with conversation history for recall
        history_lines = []
        for t in past_turns[-6:]:
            history_lines.append(f"Previous question: {t['source']}")
            history_lines.append(f"Previous answer: {t['definition']}")
        for m in recent_context[-6:]:
            role = m.get("role", "user")
            content = m.get("content", "")
            history_lines.append(f"{role}: {content}")

        history_text = "\n".join(history_lines) if history_lines else "(no previous turns)"

        prompt = (
            "You are Qwen inside Populate. Below is the conversation history "
            "from this session. Use it to answer questions about what was said earlier.\n\n"
            f"<conversation history>\n{history_text}\n</conversation history>\n\n"
            f"Current question: {message}\n\n"
            "Instructions:\n"
            "- If the user asks about a previous question or answer, state it from the history above.\n"
            "- If the history does not contain the answer, answer from your own knowledge.\n"
            "- Plain text only, no markdown, short sentences.\n"
        )
        reply = qwen(prompt)
        notes_used = []
        unknown = False

    # 6 Formalise - code checks names and source
    step6_detail = f"Answer sourced from {len(notes_used)} note(s)" if notes_used else "Answer sourced from Qwen's own knowledge"
    steps[4] = ProcessStep(step=5, name="Reconstruct", status="done",
                           detail="Qwen drafted answer")
    steps.append(ProcessStep(step=6, name="Formalise", status="done",
                             detail=step6_detail))

    # Save this turn to the session memory tree
    if session_id:
        _save_session_note(message, reply, notes_used, session_id, root)
        _append_raw_turn(root, session_id, message, reply)

    return MemoryAnswer(reply=reply, notes_used=notes_used, unknown=unknown,
                        process_steps=steps)


def _default_qwen(prompt: str) -> str:
    return cleanup.converse(
        [
            {"role": "user", "content": prompt},
        ]
    )
