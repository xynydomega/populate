# Qwen Memory QM3 - Session Memory Tree

**Built:** 2026-12-25 07:50 (approved 2026-12-25). Tests pass.

## Summary
Qwen memory is now session-based and always-on. Every chat session auto-creates a memory tree under `book-reader\data\notes\sessions\<session-id>\` and each turn is saved there as a concept note. Qwen answers from matched notes when they exist, or from its own knowledge when no note matches — no more "not in my notes."

The harness runs the six-step Populate loop internally. Process steps are stored in the memory tree note; the chat UI shows only the formalized reply (thought process erased from view).

Both `/api/map/chat` and `/api/chat` are wired through the harness with session IDs.

## Tests
`test_ai08_session_memory.py` passed; `test_ai07_memory_harness.py`, `test_ai02_map_chat.py`, `test_ai04_chat_room.py`, `test_ai05_chat_history.py` still pass. `test_ai08_session_memory.py` added to `run_tests.py`.

## Files changed
- `book-reader\harness.py` — auto session memory tree, Qwen answers from own knowledge when no match, process stored in note
- `book-reader\app.py` — both chat endpoints wired through harness, session_id passed
- `book-reader\test_ai07_memory_harness.py` — updated for no-miss behavior
- `book-reader\test_ai04_chat_room.py` — mocks `harness.answer` instead of `cleanup.converse`
- `book-reader\test_ai02_map_chat.py` — mocks `harness.answer`
- `book-reader\test_ai08_session_memory.py` (new) — session tree auto-created, turns saved as notes
- `book-reader\run_tests.py` — added QM3 suite
- Docs: `QWEN-MEMORY.md`, `CBC PEDIGREE.md`, `docs\completed-index.md`, `CHANGELOG.md`

## What the user can do
Ask anything in the map chat or Qwen chat. Qwen answers from matched notes when they exist, or from its own knowledge when they don't. Every turn is saved to `book-reader\data\notes\sessions\<session-id>\<slug>\concept.json` — visible at the backend. The chat UI shows only the formalized response.

## Known limits
Code can check that an answer matches a note, not that the note is true. You confirm notes. Process steps are stored in the memory tree but not shown in the chat UI.

## Manual test
Manual test passed 2026-12-26: chat remembers session - earlier turns in the same chat were recalled.
