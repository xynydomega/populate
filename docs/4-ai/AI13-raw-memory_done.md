# Qwen Memory QM4.1 - Append-Only Raw Turn Storage

**Built:** 2026-12-25 20:58 (approved 2026-12-25 20:53). Tests pass. Manual test passed 2026-12-25 21:45.

## Summary
Every chat exchange is now also appended to `book-reader\data\notes\conversations\<session-id>\turns.jsonl` — one JSON line per message (user, then assistant), each with `turn_number`, `session_id`, `role`, `content`, and a timezone-aware `created_at`. Lines are only ever appended, never rewritten, so asking the same question twice no longer overwrites the first turn (the old session-note folder is still named from the question text). `_raw_turns()` reads the log back in file order, skipping blank/broken lines.

Storage is additive: the existing QM3 session-note save and QM3b recall (`_save_session_note`, `_session_history`) are unchanged, and neither `/api/chat` nor `/api/map/chat` changed — both already passed `session_id` into `harness.answer`.

## Tests
`test_ai13_raw_memory.py` passed: same question twice → 4 lines (turns 1,1,2,2) with roles and distinct answers intact, timezone-aware timestamps, QM3 session note still created, second session separate starting at turn 1, unknown session → `[]`, broken lines skipped and numbering continues. Full `run_tests.py`: **27/27 suites passed**.

## Files changed
- `book-reader\harness.py` — `_append_raw_turn()` + `_raw_turns()` added; `answer()` calls `_append_raw_turn` beside `_save_session_note`
- `book-reader\test_ai13_raw_memory.py` (new)
- `book-reader\run_tests.py` — QM4.1 suite added
- Docs: `populate memory structure.md` (new, 2026-12-25 20:38), `QWEN-MEMORY.md`, `CBC PEDIGREE.md`, `docs\completed-index.md`, `docs\4-ai\AI13-raw-memory_done.md` (new), `CHANGELOG.md`

## What the user can do
Chat works exactly as before. To verify: ask "What is statistics?" twice plus one more question, then open `book-reader\data\notes\conversations\<session-id>\turns.jsonl` — expect 6 lines (turns 1,1,2,2,3,3) with both copies present. Restart the server (`run`) and ask once more — expect turn 4 appended, nothing lost.

## Known limits
Each turn is stored twice for now (old session concept note still drives recall, plus the raw log). Switching recall to raw turns is QM4.2. Raw turns are backend files only — no screen shows them yet. The old session-note overwrite behaviour remains until that later phase retires it.

## Manual test
**Passed 2026-12-25 21:45.** User asked the identical question twice in one chat ("what is statistics man", turns 5–6) — both copies preserved. Following turns (7–8) were appended in the same file after the restart sequence: 16 lines, turn numbers 1–8, nothing overwritten or reset.
