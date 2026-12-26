# Qwen Memory AI15 (QM4.2) - Raw Recall

**Built:** 2026-12-25 22:08 (approved 2026-12-25 22:01). Tests pass (28/28 suites). Manual test pending (user).

## Summary
Conversation recall now reads from the append-only raw log (`conversations/<session-id>/turns.jsonl`, QM4.1) instead of the old session-note folders. `_session_history(root, session_id)` pairs each user line with the following assistant line of the same `turn_number`, in file order, and returns them oldest first; unpaired user lines (crash mid-turn) are ignored. The prompt still shows the same `Previous question:` / `Previous answer:` lines, so chat looks and behaves as before — only the source changes. If no paired raw turns exist (pre-QM4.1 sessions), it falls back to the legacy reading of `sessions/<session-id>/**/concept.json`.

Session-note saving is unchanged this phase (duplicate storage retired in a later phase).

## Tests
`test_ai15_raw_recall.py` passed: raw pairs returned in order with correct pairing; deleting session-note files does not change recall; a third question is answered from raw history; a lone orphan user line is ignored; legacy-only session still recalls via fallback; unknown session reads as empty. Full `run_tests.py`: **28/28 suites passed**.

## Files changed
- `book-reader\harness.py` - `_session_history` rewritten to read paired raw turns first, legacy fallback
- `book-reader\test_ai15_raw_recall.py` (new)
- `book-reader\run_tests.py` - QM4.2 suite added
- Docs: `CBC PEDIGREE.md`, `docs\completed-index.md`, `docs\4-ai\AI15-raw-recall_done.md` (new), `CHANGELOG.md`

## What the user can do
Ask the bot what was said earlier in the same chat; it answers from the true chronological raw record. Chat looks and behaves exactly as before; recording continues silently at the back. To verify: in a chat with logged turns, ask "What was my first question in this chat?" - expect the reply to refer to the first logged question. To verify raw-only recall: delete the session-note files for a session; recall of that session's turns must still work.

## Known limits
The chat page's first message (with no `session_id`) is still not in the raw log — that exchange is kept by `chats.save_turn` only. Endpoint-phase work (QM4.5 in the QM4 spec) will cover it.
Old session-note saving still duplicates storage until the later phase retires it.

## Manual test
**Pending user test.** Steps: restart the server (`run`), continue tonight's chat (first logged question was "whats your name"), ask: "What was my first question in this chat?" - expect the reply to refer to that first logged question. Then ask anything twice - both replies normal, history order unchanged.
