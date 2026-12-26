"""Qwen Memory QM2: harness answers from matched notes, or from its own knowledge if none match."""
import tempfile
from pathlib import Path

import harness
import notes


def note(name, **changes):
    base = {
        "name": name,
        "definition": f"{name} definition.",
        "attributes": [{"name": "collecting", "behaviours": ["gathers data"]}],
        "purpose": "To understand data.",
        "relationships": ["data"],
        "source": f"{name} definition.",
        "date": "2026-12-25",
        "verified": False,
    }
    base.update(changes)
    return base


def fake_qwen(prompt: str) -> str:
    """Pretend Qwen answers only from the notes in the prompt."""
    for line in prompt.splitlines():
        if line.startswith("name: "):
            return f"My notes say {line[len('name: '):]}."
    return "fallback answer"


def main():
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        notes.save_note(["Maths", "Statistics"], note("Statistics", verified=True), root)
        notes.save_note(["Maths", "Algebra"], note("Algebra", verified=False), root)

        # known concept -> answered from note
        res = harness.answer("What is statistics?", qwen=fake_qwen, root=root)
        assert not res.unknown
        assert res.notes_used and res.notes_used[0]["name"] == "Statistics"
        assert res.reply == "My notes say Statistics."

        # unknown concept -> Qwen answers from its own knowledge (no "not in my notes")
        res = harness.answer("What is quantum physics?", qwen=fake_qwen, root=root, session_id="test-session")
        assert not res.unknown
        assert res.reply == "fallback answer"
        assert res.notes_used == []

        # unverified note is still used but flagged
        res = harness.answer("What is algebra?", qwen=fake_qwen, root=root)
        assert not res.unknown
        assert res.notes_used[0]["name"] == "Algebra"
        assert res.notes_used[0]["verified"] is False

    print("QM2 HARNESS TESTS PASSED")


if __name__ == "__main__":
    main()
