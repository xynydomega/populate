# AI15 Raw Recall (QM4.2) - Build Plan

## Status
- **2026-12-25 21:53:** planned. **Not approved. Nothing built.**
- **Approved 2026-12-25 22:01:** QM4.2/AI15 approved by user. Build only: `harness.py`, `test_ai15_raw_recall.py` (new), `run_tests.py`.
- **2026-12-25 22:08:** built. `_session_history` reads paired raw turns in file order, legacy fallback; `test_ai15_raw_recall.py` added; full `run_tests.py` 28/28 suites. Manual test passed 2026-12-26 (chat with logged turns; "What was my first question in this chat?" referred to the first logged question). Record: `docs\4-ai\AI15-raw-recall_done.md`.
- Umbrella plan: `AI03-memory_plan.md` (QM4.1 = AI13 ✅ manual passed 2026-12-25 21:45; QM4.1b = AI14 ✅ manual passed 2026-12-25 21:45).

## Goal
Conversation recall reads from the append-only raw log (`conversations/<session-id>/turns.jsonl`, QM4.1) in true chronological order, instead of from the old per-question session-note folders whose order was by folder path. The LLM still gets the same history shape as today (`Previous question:` / `Previous answer:` lines), so replies behave the same — only the source changes.

## Build Plan
Steps (only after approval):
1. `book-reader\harness.py` — rewrite `_session_history(root, session_id)` to build history primarily from `_raw_turns(root, session_id)`: pair each user line with the following assistant line of the same `turn_number`, in file order, returning `{turn_number, name (user text, first 40 chars stripped), source (user content), definition (assistant content), date (created_at date part)}`. Unpaired user lines (e.g. a crash mid-turn) and assistant lines without a user are ignored. If no paired raw turns exist, fall back to the existing legacy reading of `sessions/<session-id>/**/concept.json` (unchanged code), so pre-QM4.1 sessions still recall. `_save_session_note` and its call in `answer()` stay unchanged this phase (duplicate storage retired in a later phase).
2. `book-reader\test_ai15_raw_recall.py` (new) — Qwen mocked: (a) two turns → history returns both pairs in order with roles paired correctly; (b) deleting the temp session-note files still leaves recall working from raw alone, and a third question ("What was my first question?") is answered from that history; (c) a session with only a legacy session note (no raw file) still returns that turn via the fallback; (d) a lone trailing user raw line is ignored; (e) unknown session → `[]`.
3. `book-reader\run_tests.py` — add `test_ai15_raw_recall.py` after `test_ai13_raw_memory.py` (28 suites total).

Explicitly out of scope: no `notes.py`/`app.py`/frontend/schema change; no deletion or retirement of session-note saving (later phase); no change to the chat page's first-message `session_id=None` path (that exchange is kept by `chats.save_turn`, raw logging starts when a session id exists — endpoint-phase work, QM4.5 in the QM4 spec).

## Test
- `test_ai15_raw_recall.py` passes (raw-primary recall, legacy fallback, orphan ignored, unknown session empty).
- Existing recall suites still pass unchanged: `test_ai09_chat_recall.py`, `test_ai13_raw_memory.py`, `test_ai08_session_memory.py`.
- Full `run_tests.py` passes (28 suites).

## Manual Testing
After build: restart the server (`run` from `C:\Projects\Populate`). In a chat that already has several logged turns (e.g. tonight's chat, whose first logged question was "whats your name"), ask: "What was my first question in this chat?" — expect the reply to refer to that first logged question. Then ask anything twice — both replies normal, history order unchanged. No files need opening.

## User Capabilities
Ask the bot what was said earlier in the same chat and it answers from the true chronological raw record. Chat looks and behaves exactly as before; recording continues silently at the back.
