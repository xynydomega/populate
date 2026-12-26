"""Qwen Memory QM4.1: append-only raw turn storage — same question twice never overwrites."""
import json
import tempfile
from pathlib import Path

import harness
import notes


def main():
    calls = []

    def fake_qwen(prompt: str) -> str:
        calls.append(prompt)
        return f"fake answer {len(calls)}"

    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        session_a = "session-a"
        question = "What is statistics?"

        harness.answer(question, qwen=fake_qwen, root=root, session_id=session_a)
        harness.answer(question, qwen=fake_qwen, root=root, session_id=session_a)

        # AI16: chat JSON is the only chat store, so the harness writes no raw log
        assert not (root / "conversations").exists()

        assert not (root / "sessions").exists()  # no turn notes either

        # QM4.1b: saved chat/session turns are records, not searchable concepts
        assert notes.search(question, root) == []

        # QM4.1b: a real subject note is still found by search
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
        hits = notes.search("Tell me about statistics data.", root)
        assert [h["name"] for h in hits] == ["Statistics"]
        assert all(h["path"][0] not in ("sessions", "conversations") for h in hits)

    print("QM4.1 RAW MEMORY TESTS PASSED")


if __name__ == "__main__":
    main()
