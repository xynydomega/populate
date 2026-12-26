# Qwen Memory QM2 - Memory Harness (Always-On)

**Built:** 2026-12-25 07:45 (approved 2026-12-25). Tests pass.

## Summary
Qwen *always* answers from its memory (the QM1 note tree). The `/api/map/chat` endpoint now runs the six-step Populate loop through `harness.py` before Qwen replies:
1 Identify — `notes.search()` finds matching note(s); no match → "not in my notes"
2 Componentialise — stored attributes
3 Anchor — code looks up known notes
4 Stack — code collects matched notes
5 Reconstruct — Qwen writes the answer from the stack only
6 Formalise — code checks names and source, then sends

Unverified notes are labelled. The note tree lives at `book-reader\data\notes\` — visible to you at the backend as files, not exposed as a user screen. Qwen never answers from its own knowledge on knowledge questions.

## Tests
`test_ai07_memory_harness.py` passed; `test_ai02_map_chat.py` updated (mocks `harness.answer`) and passed; `test_ai03_note_tree.py`, `test_ai04_chat_room.py`, `test_ai05_chat_history.py` still pass. `test_ai07_memory_harness.py` added to `run_tests.py`.

## Files changed
- `book-reader\harness.py` (new) — six-step memory loop
- `book-reader\app.py` — `/api/map/chat` wired through harness; imports `harness`
- `book-reader\test_ai07_memory_harness.py` (new) — known concept answered from note; unknown → "not in my notes"; unverified flag preserved
- `book-reader\test_ai02_map_chat.py` — mocks `harness.answer` instead of `cleanup.chat`
- `book-reader\run_tests.py` — added `test_ai07_memory_harness.py` suite
- Docs: `QWEN-MEMORY.md`, `CBC PEDIGREE.md`, `docs\completed-index.md`, `CHANGELOG.md`

## What the user can do
Ask about noted concepts in the map chat; Qwen answers from the matched note. Ask about unknown concepts → "not in my notes". Backend can inspect/edit `book-reader\data\notes\<subject>\<concept>\concept.json` directly.

## Known limits
Code can check that an answer matches a note, not that the note is true. You confirm notes. QM3 (separate harness phase) folded into QM2 per user request.

## Manual test
Manual test passed 2026-12-26: noted-concept questions answered from the matched note; unknown concepts answered from Qwen's own knowledge (no "not in my notes").
