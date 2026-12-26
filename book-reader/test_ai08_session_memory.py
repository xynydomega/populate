"""AI08: replies work without notes, and the harness writes no turn notes (AI16)."""
import tempfile
from pathlib import Path
from unittest.mock import patch

import chats
import harness


def fake_qwen(prompt: str) -> str:
    return "Qwen answer: " + prompt.split("Current question:")[1].strip()[:30]


def main():
    with tempfile.TemporaryDirectory() as tmp, patch.object(chats, "CHATS_DIR", Path(tmp) / "chats"):
        root = Path(tmp)
        for question in ("What is the meaning of life?", "Tell me about gravity."):
            res = harness.answer(question, qwen=fake_qwen, root=root, session_id="session-abc")
            assert not res.unknown and res.notes_used == []
            assert res.reply == "Qwen answer: " + question[:30]
        assert not (root / "sessions").exists()

    print("QM3 SESSION MEMORY TESTS PASSED")


if __name__ == "__main__":
    main()
