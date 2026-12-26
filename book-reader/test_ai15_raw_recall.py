"""AI15/QM4.2: recall reads paired raw turns chronologically, legacy sessions fall back."""
import json
import tempfile
from pathlib import Path

import harness


def fake_qwen(prompt: str) -> str:
    """Pretend Qwen uses the history in the prompt."""
    if "(no previous turns)" in prompt:
        return "normal first answer"
    for line in prompt.splitlines():
        if line.startswith("Previous question: "):
            return f"You previously asked: {line[len('Previous question: '):]}"
    return "Qwen answer: " + prompt[:30]


def main():
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        session_id = "session-raw"

        # Two turns -> history pairs them from the raw log, in order
        harness.answer("What is statistics?", qwen=fake_qwen, root=root, session_id=session_id)
        harness.answer("Tell me about gravity.", qwen=fake_qwen, root=root, session_id=session_id)

        history = harness._session_history(root, session_id)
        assert [h["turn_number"] for h in history] == [1, 2]
        assert [h["source"] for h in history] == ["What is statistics?", "Tell me about gravity."]
        assert history[0]["definition"] == "normal first answer"
        assert history[1]["definition"] == "You previously asked: What is statistics?"
        assert all(len(h["date"]) == 10 for h in history)

        # Raw is the primary source: deleting session-note files changes nothing
        for file in (root / "sessions" / session_id).rglob("concept.json"):
            file.unlink()
        assert [h["source"] for h in harness._session_history(root, session_id)] == [
            "What is statistics?", "Tell me about gravity."]

        # Third turn recalls the first question from raw history
        res = harness.answer("What was my first question?", qwen=fake_qwen, root=root, session_id=session_id)
        assert "statistics" in res.reply.lower()
        assert len(harness._session_history(root, session_id)) == 3

        # A lone trailing user line (no assistant reply yet) is ignored
        turns_file = root / "conversations" / session_id / "turns.jsonl"
        orphan = {"turn_number": 99, "session_id": session_id, "role": "user",
                  "content": "orphan question", "created_at": "2026-12-25T22:01:00+01:00"}
        with turns_file.open("a", encoding="utf-8") as f:
            f.write(json.dumps(orphan, ensure_ascii=False) + "\n")
        history = harness._session_history(root, session_id)
        assert len(history) == 3
        assert "orphan question" not in [h["source"] for h in history]

        # Legacy fallback: a session with only an old session note still recalls
        legacy_id = "session-legacy"
        harness._save_session_note("Legacy question?", "legacy answer", [], legacy_id, root)
        legacy = harness._session_history(root, legacy_id)
        assert len(legacy) == 1
        assert legacy[0]["source"] == "Legacy question?"
        assert legacy[0]["definition"] == "legacy answer"

        # Unknown session reads as empty
        assert harness._session_history(root, "no-such-session") == []

    print("AI15 RAW RECALL TESTS PASSED")


if __name__ == "__main__":
    main()
