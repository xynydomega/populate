# Qwen Memory QM3b - Conversation Recall

**Built:** 2026-12-25 07:55 (approved 2026-12-25). Tests pass.

**Refined 2026-12-25 07:58:** Recall prompt made explicit — past turns labeled "Previous question"/"Previous answer", with clear instructions for Qwen to recall from history rather than echo.

## Summary
Qwen now remembers conversation history within a session. Every turn is saved to `book-reader\data\notes\sessions\<session-id>\<slug>\concept.json` with a timestamp. When Qwen answers:

- If no session context exists at all (first message ever), Qwen replies: "the chat is empty — this is your first message"
- If there are past turns, Qwen receives recent conversation history + relevant past notes so it can recall what was said earlier
- Qwen answers from matched notes when they exist, or from its own knowledge when no note matches — no "not in my notes"

Both `/api/map/chat` and `/api/chat` pass conversation context through the harness.

## Tests
`test_qm3b_conversation_recall.py` passed; `test_qm1_notes.py`, `test_qm2_harness.py`, `test_qm3_session_memory.py`, `test_map_chat.py`, `test_c1_chat.py`, `test_c2_history.py` still pass. `test_qm3b_conversation_recall.py` added to `run_tests.py`.

## Files changed
- `book-reader\harness.py` — `answer()` accepts `context` param, searches session history, first-message reply
- `book-reader\app.py` — `/api/chat` passes `chats.context(chat, message)` to harness
- `book-reader\test_qm2_harness.py` — passes session_id for unknown-concept test
- `book-reader\test_qm3_session_memory.py` — fake_qwen updated for new prompt format
- `book-reader\test_qm3b_conversation_recall.py` (new) — first-message reply, Qwen recalls past turns
- `book-reader\run_tests.py` — added QM3b suite
- Docs: `QWEN-MEMORY.md`, `CBC PEDIGREE.md`, `completed components\README.md`, `CHANGELOG.md`

## What the user can do
Ask anything in the map chat or Qwen chat. Qwen recalls previous turns in the same session. First message gets "the chat is empty — this is your first message". Every turn saved to session memory tree — visible at the backend.

## Known limits
Code can check that an answer matches a note, not that the note is true. You confirm notes. Conversation recall is per-session only (not across different chat_ids).
