# Qwen Chat C1 — Chat Page

**Built:** 2026-12-25 (approved 2026-12-25). Manual test pending.

## Summary
A chat page at `/chat`, opened from the reader in a new tab. Conversations are saved in `data\chats\`; the latest one reopens. Qwen gets the last 6 messages.

## Tests
`test_ai04_chat_room.py` passed; `run_tests.py` 21/21 passed (2026-12-25). Model was mocked.

## Files
- `static\chat.html`, `chats.py`, `test_ai04_chat_room.py` (new)
- `app.py`, `cleanup.py`, `static\index.html`, `run_tests.py`

## What you can do
Hold a back-and-forth conversation and come back to it.

## Known limits
Only the latest chat can be reopened (history list is C2). Replies appear all at once. No voice or memory notes yet.
