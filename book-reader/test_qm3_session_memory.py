"""Qwen Memory QM3: session memory tree auto-created, turns saved as notes, no "not in my notes"."""
import tempfile
from pathlib import Path

import harness
import notes


def fake_qwen(prompt: str) -> str:
    # Extract the actual question from the prompt template
    if "Current question:" in prompt:
        question = prompt.split("Current question:")[1].strip()
        return "Qwen answer: " + question[:30].rstrip()
    return "Qwen answer: " + prompt[:30].rstrip()


def main():
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        session_id = "session-abc"

        # Unknown concept -> Qwen answers from own knowledge, no "not in my notes"
        res = harness.answer(
            "What is the meaning of life?",
            qwen=fake_qwen,
            root=root,
            session_id=session_id,
        )
        assert not res.unknown
        assert res.reply == "Qwen answer: What is the meaning of life?"
        assert res.notes_used == []

        # Session memory tree was created
        session_dir = root / "sessions" / session_id
        assert session_dir.is_dir()
        # A concept note was saved for this turn
        concept_files = list(session_dir.rglob("concept.json"))
        assert len(concept_files) == 1
        import json
        saved = json.loads(concept_files[0].read_text(encoding="utf-8"))
        assert saved["source"] == "What is the meaning of life?"
        assert saved["definition"] == "Qwen answer: What is the meaning of life?"

        # Second turn in same session - saved as another note
        res2 = harness.answer(
            "Tell me about gravity.",
            qwen=fake_qwen,
            root=root,
            session_id=session_id,
        )
        assert not res2.unknown
        concept_files = list(session_dir.rglob("concept.json"))
        assert len(concept_files) == 2

    print("QM3 SESSION MEMORY TESTS PASSED")


if __name__ == "__main__":
    main()
