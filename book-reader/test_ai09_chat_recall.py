"""Qwen Memory QM3b: conversation recall — Qwen remembers past turns in a session."""
import tempfile
from pathlib import Path

import harness
import notes


def fake_qwen(prompt: str) -> str:
    """Pretend Qwen uses the history in the prompt."""
    if "(no previous turns)" in prompt:
        return "normal first answer"
    # Look for a previous question in the history
    for line in prompt.splitlines():
        if line.startswith("Previous question: "):
            return f"You previously asked: {line[len('Previous question: '):]}"
    return "Qwen answer: " + prompt[:30]


def main():
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        session_id = "session-recall"

        # First message ever -> normal LLM reply, never the canned "chat is empty"
        res = harness.answer(
            "What is statistics?",
            qwen=fake_qwen,
            root=root,
            session_id=session_id,
        )
        assert res.reply == "normal first answer"
        assert "chat is empty" not in res.reply.lower()
        assert res.notes_used == []

        # Second turn -> Qwen recalls previous turn from history
        res = harness.answer(
            "What was my first question?",
            qwen=fake_qwen,
            root=root,
            session_id=session_id,
        )
        assert "statistics" in res.reply.lower()

        # Save a matched note then query it
        notes.save_note(["Maths", "Statistics"], {
            "name": "Statistics",
            "definition": "Statistics is the study of data.",
            "attributes": [],
            "purpose": "Learn data.",
            "relationships": ["maths"],
            "source": "book",
            "date": "2026-12-25",
            "verified": True,
        }, root)
        res = harness.answer(
            "Tell me about statistics.",
            qwen=fake_qwen,
            root=root,
            session_id=session_id,
        )
        assert res.notes_used and res.notes_used[0]["name"] == "Statistics"

    print("QM3B CONVERSATION RECALL TESTS PASSED")


if __name__ == "__main__":
    main()
