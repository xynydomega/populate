# Qwen Memory QM4.1b - Normal Replies, No Canned First Message

**Built:** 2026-12-25 21:25 (approved 2026-12-25 21:20). Tests pass. Manual test passed 2026-12-25 21:45.

## Summary
The QM3 canned reply "the chat is empty — this is your first message" is removed: no-hit messages always take the normal own-knowledge path in `harness.answer`, with whatever conversation history exists (none at the very start — the dated raw log already records the start, so nothing needs announcing). Backend recording is unchanged and silent: QM4.1's `turns.jsonl` append and the existing session-note save both still happen.

`notes.build_index()` now skips the top-level `sessions/` and `conversations/` folders, so saved chat turns are no longer indexed or matched as searchable concept notes. This breaks the loop where a canned reply saved as a chat note named by the question was later found by search and repeated (and where "hello" matched an old saved `hello` chat note, adding "This information is unverified"). Real subject/concept notes are indexed and searched exactly as before (verified live: searches for `hello` and `whats good man` now return no session notes).

## Tests
`test_ai09_chat_recall.py` updated: first turn gets a normal reply (fake Qwen returns "normal first answer" on no-history, asserted never the canned text), second turn still recalls the first question from history, matched subject note still used. `test_ai13_raw_memory.py` updated: `notes.search` finds no saved session note for the identical question, while a real saved subject note is still found. Full `run_tests.py`: **27/27 suites passed** (2026-12-25 21:25).

## Files changed
- `book-reader\harness.py` — canned first-message branch deleted; no-hit replies always use the own-knowledge path with history
- `book-reader\notes.py` — `build_index()` skips `sessions/` and `conversations/`
- `book-reader\test_ai09_chat_recall.py` — normal first reply + recall of first question
- `book-reader\test_ai13_raw_memory.py` — search-isolation assertions
- Docs: `QWEN-MEMORY.md`, `CBC PEDIGREE.md`, `docs\completed-index.md`, `docs\4-ai\AI14-raw-memory-b_done.md` (new), `CHANGELOG.md`

## What the user can do
Restart the server (`run`), start a brand-new chat, and type `whats good man` first — expect a normal reply, never "chat is empty". Type `hello` — expect a normal reply with no "unverified" tacked on. Ask the same question twice — both replies normal. Chat looks and behaves the same otherwise; recording continues at the back.

## Known limits
Old session-note files stay on disk (still used for per-session recall history by `_session_history`, just no longer searched as concepts) — nothing was deleted. On the chat page the very first message still reaches the harness with `session_id=None`, so that one exchange is kept by `chats.save_turn` but not yet in `turns.jsonl` (QM4.1 behaviour, unchanged). Switching recall to read raw turns chronologically is QM4.2.

## Manual test
**Passed 2026-12-25 21:45.** User restarted the server with `run` and chatted in a new session (from 2026-12-25 21:30) — replies were normal and the new raw log (turns 1–8, checked 2026-12-25 21:45) contains no canned "chat is empty" text. Live search for `hello` and `whats good man` returned no session notes. User reported: "it worked … a bit better now".
