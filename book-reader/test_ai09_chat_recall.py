"""AI09: Qwen recalls earlier turns saved in chat JSON."""
import tempfile
from pathlib import Path
from unittest.mock import patch

import chats
import harness
import notes


def fake_qwen(prompt: str) -> str:
    if "(no previous turns)" in prompt:
        return "normal first answer"
    for line in prompt.splitlines():
        if line.startswith("user: "):
            return "You previously asked: " + line[6:]
    return "no history"


def ask(question, root, session):
    res = harness.answer(question, qwen=fake_qwen, root=root, session_id=session)
    chats.save_turn(chats.chat_id_for(session), question, res.reply)
    return res


def main():
    with tempfile.TemporaryDirectory() as tmp, patch.object(chats, "CHATS_DIR", Path(tmp) / "chats"):
        root = Path(tmp)
        session_id = "session-recall"
        res = ask("What is statistics?", root, session_id)
        assert res.reply == "normal first answer" and res.notes_used == []
        assert "statistics" in ask("What was my first question?", root, session_id).reply.lower()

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
        res = ask("Tell me about statistics.", root, session_id)
        assert res.notes_used and res.notes_used[0]["name"] == "Statistics"

    print("QM3B CONVERSATION RECALL TESTS PASSED")


if __name__ == "__main__":
    main()
