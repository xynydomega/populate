"""Qwen Memory QM3c: always run all 6 steps on every reply, return process_steps."""
import tempfile
from pathlib import Path
from unittest.mock import patch

import chats

import harness
import notes


def fake_qwen(prompt: str) -> str:
    return "Qwen answer"


def main():
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        session_id = "session-process"

        # Unknown concept - no matching note - but all 6 steps should still run
        res = harness.answer(
            "What is the quadratic formula?",
            qwen=fake_qwen,
            root=root,
            session_id=session_id,
        )

        # All 6 steps present
        assert len(res.process_steps) == 6, f"Expected 6 steps, got {len(res.process_steps)}"
        step_names = [s.name for s in res.process_steps]
        assert step_names == ["Identify", "Componentialise", "Anchor", "Stack", "Reconstruct", "Formalise"]

        # Step 1 done, found 0 matches
        assert res.process_steps[0].status == "done"
        assert "No matching note found" in res.process_steps[0].detail

        # Steps 2, 3 skipped (no matched note)
        assert res.process_steps[1].status == "skipped"
        assert res.process_steps[2].status == "skipped"

        # Step 4 done (stacked 0 notes + context turns)
        assert res.process_steps[3].status == "done"

        # Step 5 done (Qwen drafted answer)
        assert res.process_steps[4].status == "done"

        # Step 6 done (formalised)
        assert res.process_steps[5].status == "done"

        # Chat JSON is the only record; the harness writes no turn note
        with patch.object(chats, "CHATS_DIR", root / "chats"):
            chat_id = chats.chat_id_for(session_id)
            chats.save_turn(chat_id, "What is the quadratic formula?", res.reply)
            saved = [m["content"] for m in chats.load(chat_id)["messages"]]
            assert saved == ["What is the quadratic formula?", "Qwen answer"]
        assert not (root / "sessions").exists()

        # Now save a known note and query it - all 6 steps still run
        notes.save_note(["Maths", "Quadratic formula"], {
            "name": "Quadratic formula",
            "definition": "x = (-b ± sqrt(b^2 - 4ac)) / 2a",
            "attributes": [],
            "purpose": "Solve quadratic equations.",
            "relationships": ["maths", "algebra"],
            "source": "math textbook",
            "date": "2026-12-25",
            "verified": True,
        }, root)
        res2 = harness.answer(
            "What is the quadratic formula?",
            qwen=fake_qwen,
            root=root,
            session_id=session_id,
        )
        assert len(res2.process_steps) == 6
        assert res2.process_steps[0].status == "done"
        assert "Found" in res2.process_steps[0].detail
        assert res2.process_steps[1].status == "done"  # Componentialise done when note exists
        assert res2.process_steps[2].status == "done"  # Anchor done when note exists

    print("QM3C ALWAYS-ON PROCESS TESTS PASSED")


if __name__ == "__main__":
    main()
