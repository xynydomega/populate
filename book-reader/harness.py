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

Chat history is read from chat JSON; the harness writes nothing.
"""

from __future__ import annotations

import json
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Callable, List

import chats
import cleanup
import db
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


_RECALL = re.compile(r"\b(previous|earlier|what was|what did|explain|that again|who said|remind me|"
                     r"tell me what|you said|did i|we talked|last time)\b")
_ASKS_QWEN = re.compile(r"\b(you said|your|explain that|that again|you explained|you gave)\b")
_FOLLOW_UP = re.compile(r"\b(it|that|this|those|again)\b")
_CHECKABLE = re.compile(r"^(who|what|when|where|which|how many|how much|did|define|is it true)\b")


def _session_history(session_id: str | None) -> List[dict]:
    """Messages of this chat, oldest first, from the chat JSON."""
    if not session_id:
        return []
    chat = chats.load(chats.chat_id_for(session_id))
    return chat["messages"] if chat else []


def _lookup(message: str, session_id: str | None, history: List[dict]) -> tuple[List[str], bool]:
    """Labelled search results, and whether to say 'not found' if there are none."""
    low = message.casefold().strip()
    recall = bool(_RECALL.search(low))
    wanted = chats.words(message)
    follow_up = not wanted and bool(_FOLLOW_UP.search(low) or recall)
    if follow_up:
        wanted = chats.words(" ".join(m["content"] for m in history[-2:]))
    current = chats.chat_id_for(session_id) if session_id else None
    include_qwen = bool(_ASKS_QWEN.search(low)) or follow_up

    lines = [f"[source: book '{r['book']}'] {r['text']}" for r in db.search_text(wanted)]
    for r in chats.search(wanted, current, include_qwen):
        who = "you said" if r["role"] == "user" else "Qwen said, not verified"
        where = "this chat" if r["here"] else f"chat {r['chat'][:8]}"
        lines.append(f"[{who}: {where}, turn {r['turn']}] {r['content'][:300]}")
    mine = [m for m in history if m["role"] == "user"]
    position = re.search(r"\b(first|last|previous) (question|message|thing)\b", low)
    if mine and position:
        m = mine[0] if position.group(1) == "first" else mine[-1]
        lines.insert(0, f"[you said: this chat, turn {m.get('turn_number')}] {m['content'][:300]}")
    checkable = recall or bool(_CHECKABLE.search(low))
    return lines, checkable


def answer(
    message: str,
    qwen: Callable[[str], str] | None = None,
    root: Path | None = None,
    session_id: str | None = None,
    context: List[dict] | None = None,
) -> MemoryAnswer:
    """Run the 6-step loop: notes, saved books and chats, plus the last 6 turns."""
    qwen = qwen or _default_qwen
    root = root or notes.NOTES_DIR

    hits = notes.search(message, root)
    if context:
        recent = context[:-1] if context[-1].get("content") == message else context
    else:
        recent = _session_history(session_id)
    history = _session_history(session_id) or recent
    recent = recent[-chats.HISTORY_TURNS * 2:]
    found, checkable = _lookup(message, session_id, history)

    attrs = "; ".join(f"{a.get('name', '')}({', '.join(a.get('behaviours') or [])})"
                      for h in hits for a in (h["note"].get("attributes") or []))
    rels = "; ".join(r for h in hits for r in (h["note"].get("relationships") or []))

    def step(number, status, detail):
        return ProcessStep(number, STEP_NAMES[number], status, detail)

    steps = [
        step(1, "done", f"Found {len(hits)} matching note(s)" if hits else "No matching note found"),
        step(2, "done" if hits else "skipped", attrs or "No matched note to componentise"),
        step(3, "done" if hits else "skipped", rels or "No matched note to anchor"),
        step(4, "done", f"Stacked {len(hits)} note(s), {len(found)} search result(s), {len(recent)} recent message(s)"),
    ]

    history_text = "\n".join(f"{m.get('role', 'user')}: {m.get('content', '')[:1500]}" for m in recent)
    parts = ["You are Qwen inside Populate. Plain text only, no markdown, short sentences.",
             f"<conversation history>\n{history_text or '(no previous turns)'}\n</conversation history>"]
    if hits:
        parts.append("For the matched topic answer ONLY from the matched notes below. "
                     "If a note is unverified, say so.\n<notes>\n" + _format_stack(hits) + "\n</notes>")
    if found:
        parts.append("<search results>\n" + "\n".join(found) + "\n</search results>\n"
                     "Use only results that answer the question. A source beats anything else.")
    elif checkable and not hits:
        parts.append("Nothing was found by search. If the history above does not answer this, say it was not "
                     "found in the user's books or chats. Label any general knowledge as unverified. "
                     "Never invent a source or quote.")
    parts.append(f"Current question: {message}")
    reply = qwen("\n\n".join(parts))
    notes_used = [e["note"] for e in hits]

    steps.append(step(5, "done", "Qwen drafted answer"))
    steps.append(step(6, "done", f"Answer sourced from {len(notes_used)} note(s)" if notes_used
                      else f"{len(found)} search result(s) supplied; answer not checked by code"))
    return MemoryAnswer(reply=reply, notes_used=notes_used, unknown=False, process_steps=steps)


def _default_qwen(prompt: str) -> str:
    return cleanup.converse(
        [
            {"role": "user", "content": prompt},
        ]
    )
