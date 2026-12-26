# AI16 Chat Memory Consolidation

**Built:** 2026-12-25 (approved 2026-12-25). Tests pass (29/29 suites). Manual test passed 2026-12-26 (user).

## Summary
Chat JSON is the only chat store, including map chat. The last 6 turns are always sent; older chats, notes and saved books are searched. Turn notes are no longer written.

## Tests
29/29 suites passed (2026-12-25). `test_e2e.py` not run (needs the app running).

## Files
`chats.py`, `harness.py`, `db.py`, `app.py`, `migrate_ai16.py`, `test_ai16_chat_memory.py`, tests AI08, AI09, AI10, AI13, AI15, `run_tests.py`

## Data
Old logs and missing turn notes were copied into chat JSON, checked, then deleted.

## Known limits
Search matches words, not meaning. Deleted chats cannot be recalled.
