"""AI15: history is read from chat JSON in order, each question with its reply."""
import tempfile
from pathlib import Path
from unittest.mock import patch

import chats
import harness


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
        ask("What is statistics?", root, "session-raw")
        ask("Tell me about gravity.", root, "session-raw")
        history = harness._session_history("session-raw")
        assert [m["turn_number"] for m in history] == [1, 1, 2, 2]
        assert [m["content"] for m in history] == [
            "What is statistics?", "normal first answer",
            "Tell me about gravity.", "You previously asked: What is statistics?"]
        assert "statistics" in ask("What was my first question?", root, "session-raw").reply.lower()
        assert harness._session_history("no-such-session") == []

    print("AI15 RAW RECALL TESTS PASSED")


if __name__ == "__main__":
    main()
