"""Qwen Memory QM4.1: append-only raw turn storage — same question twice never overwrites."""
import json
import tempfile
from datetime import datetime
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
        session_b = "session-b"
        question = "What is statistics?"

        # Same question twice in one session -> 4 raw lines, nothing overwritten
        harness.answer(question, qwen=fake_qwen, root=root, session_id=session_a)
        harness.answer(question, qwen=fake_qwen, root=root, session_id=session_a)

        turns_file = root / "conversations" / session_a / "turns.jsonl"
        assert turns_file.is_file()
        file_lines = [json.loads(line) for line in turns_file.read_text(encoding="utf-8").splitlines() if line.strip()]
        assert len(file_lines) == 4

        turns = harness._raw_turns(root, session_a)
        assert [t["turn_number"] for t in turns] == [1, 1, 2, 2]
        assert [t["role"] for t in turns] == ["user", "assistant", "user", "assistant"]
        assert [t["content"] for t in turns] == [question, "fake answer 1", question, "fake answer 2"]
        assert all(t["session_id"] == session_a for t in turns)
        for t in turns:
            stamp = datetime.fromisoformat(t["created_at"])
            assert stamp.tzinfo is not None  # timezone-aware, not date-only

        # QM3 compatibility: the old session concept note is still created
        concept_files = list((root / "sessions" / session_a).rglob("concept.json"))
        assert len(concept_files) == 1
        saved = json.loads(concept_files[0].read_text(encoding="utf-8"))
        assert saved["source"] == question

        # QM4.1b: saved chat/session turns are records, not searchable concepts
        assert notes.search(question, root) == []

        # A second session has its own separate raw log, starting at turn 1
        harness.answer("Tell me about gravity.", qwen=fake_qwen, root=root, session_id=session_b)
        turns_b = harness._raw_turns(root, session_b)
        assert [t["turn_number"] for t in turns_b] == [1, 1]
        assert len(harness._raw_turns(root, session_a)) == 4

        # Unknown session reads as empty
        assert harness._raw_turns(root, "no-such-session") == []

        # Blank/broken lines are skipped on read, and numbering still continues correctly
        with turns_file.open("a", encoding="utf-8") as f:
            f.write("\nbroken-line\n")
        assert len(harness._raw_turns(root, session_a)) == 4
        harness.answer("And its types?", qwen=fake_qwen, root=root, session_id=session_a)
        turns = harness._raw_turns(root, session_a)
        assert [t["turn_number"] for t in turns] == [1, 1, 2, 2, 3, 3]
        assert turns[-2]["content"] == "And its types?"
        assert turns[-1]["role"] == "assistant"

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
