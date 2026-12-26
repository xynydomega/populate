# Qwen Memory (Populate Harness) - Build Plan

## Status
- **2026-12-25:** planned. **Not approved. Nothing built.**
- **Approved 2026-12-25:** QM1 only.
- **2026-12-25 07:39:** QM1 built, 20/20 suites passed.
- **2026-12-25 07:45:** QM2 built: `harness.py` (new), `/api/map/chat` wired through harness, `test_ai07_memory_harness.py` passes, `test_ai02_map_chat.py` updated, `run_tests.py` suite added.
- **2026-12-25 07:50:** QM3 built: `harness.py` updated (auto session memory tree, Qwen answers from own knowledge when no match), `app.py` (both chat endpoints wired through harness, session_id passed), `test_ai07_memory_harness.py` + `test_ai04_chat_room.py` + `test_ai02_map_chat.py` updated, `test_ai08_session_memory.py` added, `run_tests.py` suite added.
- **2026-12-25 07:55:** QM3b built: conversation recall — `harness.answer` accepts context, searches session history, first-message reply, `app.py` passes chats.context to `/api/chat`, `test_ai09_chat_recall.py` added, all suites pass.
- **2026-12-25:** QM3c planned + approved: always run all 6 steps on every reply, return process_steps, frontend shows step-by-step reasoning indicator.
- **2026-12-25 20:46:** QM4.1 planned (append-only raw turn storage, from `populate memory structure.md`). **Not approved. Nothing built.** No code, schema, `app.py`, or frontend change until approved.
- **Approved 2026-12-25 20:53:** QM4.1 approved by user. Build only: `harness.py`, `test_ai13_raw_memory.py` (new), `run_tests.py`.
- **2026-12-25 20:58:** QM4.1 built: `harness.py` (`_append_raw_turn`/`_raw_turns`, old session-note save unchanged), `test_ai13_raw_memory.py` (new), `run_tests.py` (suite added). **27/27 suites passed.** Manual test passed 2026-12-25 21:45. Record: `docs\4-ai\AI13-raw-memory_done.md`.
- **2026-12-25 21:11:** QM4.1b planned (remove QM3 canned first-message reply; exclude session notes from concept search). **Not approved. Nothing built.**
- **Approved 2026-12-25 21:20:** QM4.1b approved by user. Build only: `harness.py`, `notes.py`, `test_ai09_chat_recall.py`, `test_ai13_raw_memory.py`.
- **2026-12-25 21:25:** QM4.1b built: canned first-message branch removed, `build_index()` skips `sessions/`+`conversations/`, QM3b/QM4 tests updated. **27/27 suites passed.** Manual test passed 2026-12-25 21:45. Record: `docs\4-ai\AI14-raw-memory-b_done.md`.
- **2026-12-25 21:45:** QM4.1 + QM4.1b manual tests passed (user). Evidence in session `0d12d82d0d6d46cca1959b61d0ebaf5e` raw log: turns 5–6 identical questions both preserved, turns 7–8 appended after restart sequence in same file (16 lines, turns 1–8); new-session replies normal with no canned text. Records updated.
- **2026-12-25 21:53:** QM4.2 planned as AI15 (recall from raw turns, chronological; see `AI15-raw-recall_plan.md`). **Not approved. Nothing built.**
- **2026-12-26:** QM1-QM3c + QM4.2 (AI15) manual tests passed (10-question map chat manual; AI15: "What was my first question in this chat?" referred to the first logged question).
- **2026-12-25 22:08:** QM4.2 (AI15) built: `_session_history` reads paired raw turns in file order, legacy session-note fallback; `test_ai15_raw_recall.py` added; **28/28 suites passed**. Manual test passed 2026-12-26. Record: `docs\4-ai\AI15-raw-recall_done.md`.
- **Approved 2026-12-25 22:01:** QM4.2/AI15 approved by user. Build only: `harness.py`, `test_ai15_raw_recall.py` (new), `run_tests.py`.

## Goal
Qwen answers *from* a checkable note tree and follows the Populate loop. This is a harness for Qwen, run by code — Qwen answers from matched notes when they exist, or from its own knowledge when no note matches (no "not in my notes"). Qwen recalls past turns from conversation history.

## Note tree
```text
book-reader\data\notes\
  <subject>\
    <concept>\
      concept.json
      <aspect>\
        concept.json        (an aspect is a concept; it can hold more)
  sessions\
    <session-id>\
      <concept-name>\
        concept.json        (one note per chat turn, auto-created)
```

Each `concept.json`: name, definition, attributes (each with behaviours), purpose, relationships, source sentence, date, verified (yes/no).

## The loop
| Step | Done by |
|---|---|
| 1 Identify | Code finds the note. No note = auto-create one from the message. |
| 2 Componentialise | Stored attributes; Qwen drafts them for a new concept |
| 3 Anchor | Code looks up known notes; Qwen words the link |
| 4 Stack | Code collects and saves the anchors |
| 5 Reconstruct | Qwen writes the answer from the stack only |
| 6 Formalise | Code checks names and source, then sends |

The loop applies to every knowledge reply. Steps with no work are skipped by code, so it stays usually one Qwen call. Greetings skip it.

**Always-on:** QM2 attaches this harness so Qwen *must* use memory on knowledge replies — not optionally.

**QM3 additions:** every chat session auto-creates a memory tree under `data/notes/sessions/<session-id>/`; every turn is saved as a note; when no note matches, a concept note is auto-created instead of replying "not in my notes"; the harness returns the 6-step process plus the final formalized reply; the frontend shows only the formalized response (thought process erased from view, stored in the memory tree).

## QM4.1 plan — append-only raw turn storage (planned 2026-12-25 20:46, Approved 2026-12-25 20:53)

Scope: QM4.1 only (spec §13 Problem 1/2, §14 QM4.1, §20). Fix the overwrite: today `harness.py:_save_session_note` names the session folder from `message[:40]`, so asking the same question twice overwrites the first turn, and ordering is by folder path with a date-only field.

Storage (additive, backward-compatible): `data/notes/conversations/<session-id>/turns.jsonl` under the same `root` `harness.answer` already receives — one JSON line appended per message, never rewritten:
`{"turn_number":1,"session_id":"...","role":"user","content":"...","created_at":"2026-12-25T20:46:00+01:00"}`
then the matching assistant line with the same `turn_number`. Next turn number = highest existing + 1 (1 if none).

Steps (only after approval):
1. `book-reader\harness.py` — add `_append_raw_turn(root, session_id, message, reply)` (mkdir `conversations/<session-id>/`, compute next `turn_number`, append user line then assistant line with timezone-aware `created_at`) and `_raw_turns(root, session_id)` (read `turns.jsonl` in file order, skip blank/broken lines, `[]` if none). In `answer()`, call `_append_raw_turn` beside the existing `_save_session_note` call. Keep `_save_session_note` and `_session_history` unchanged this phase, so QM3/QM3b recall and existing tests pass untouched.
2. `book-reader\test_ai13_raw_memory.py` (new) — QM4.1 tests below, Qwen mocked (pattern from `test_ai08_session_memory.py`).
3. `book-reader\run_tests.py` — add `test_ai13_raw_memory.py` after QM3c.

Explicitly out of scope for QM4.1: no `notes.py` schema change, no `build_index`/`search` change, no `app.py`/frontend change (both endpoints already pass `session_id` to `harness.answer`), no switching recall to raw turns (QM4.2), no Identify/Anchor/Stack work (QM5+).

## QM4.1b plan — normal replies, no canned first message, no search pollution (planned 2026-12-25 21:11, Approved 2026-12-25 21:20)

Why (user manual test 2026-12-25 21:02): a new chat could answer "the chat is empty — this is your first message", and that canned text was then saved as a session note named by the question. Because `notes.build_index()` walks all of `data/notes/` including `sessions/`, later identical messages match that saved chat note and repeat it. "hello" likewise matched an old saved `hello` session note and got an "unverified" tacked on. QM4.1's raw log itself worked (both exchanges appended, nothing overwritten).

Goal: the LLM replies normally from the first message (with whatever history exists — none at the very start, which the timestamps/raw log already record), while backend recording (QM4.1 raw log + existing session-note save) continues silently. The canned sentence is never generated or saved again.

Steps (only after approval):
1. `book-reader\harness.py` — delete the first-message `elif` branch in `answer()` (the `reply = "the chat is empty — this is your first message"` case). No-hit replies always take the existing own-knowledge path, with history if there is any.
2. `book-reader\notes.py` — in `build_index()`, skip files whose first path part under root is `sessions` or `conversations`. Real subject/concept notes are still indexed and searched exactly as before; saved chat turns no longer become searchable "concepts".
3. `book-reader\test_ai09_chat_recall.py` — fake Qwen replies normally on a first turn (no canned text); assert first reply is that normal answer, and second turn still recalls the first question from history.
4. `book-reader\test_ai13_raw_memory.py` — add search-isolation assertions: after identical questions, `notes.search(...)` finds no session note, while a real saved subject note is still found.

Explicitly out of scope: no deletion of old session notes on disk (they remain for per-session recall history, just excluded from concept search), no switch of `_session_history` to raw turns (QM4.2), no `app.py`/frontend/schema change, no new suite in `run_tests.py` (both test files are already registered). Known limit carried over: on the chat page the very first message still reaches the harness with `session_id=None` (chat id is created after the reply), so that one exchange is kept by `chats.save_turn` but not yet in `turns.jsonl` — backend recording from the second message onward is QM4.1 behaviour, unchanged here.

## Build Plan
| Phase | Steps | Files |
|---|---|---|
| QM1 Tree | 1. Create, read, validate notes. 2. Build a search index. | `notes.py` (new), `test_ai03_note_tree.py` (new), `run_tests.py` |
| QM2 Harness ✅ | 1. `harness.py`: six-step loop (identify→formalise), Qwen answers from matched notes only, unverified labelled. 2. Wire `/api/map/chat` in `app.py` through the harness. 3. Unit test with Qwen mocked. | `harness.py` (new), `app.py`, `test_ai07_memory_harness.py` (new), `run_tests.py` |
| QM3 Session Memory ✅ | 1. `harness.py`: auto-create session memory tree under `data/notes/sessions/<session-id>/`, save each turn as a note, Qwen answers from own knowledge when no match (no "not in my notes"). 2. `app.py`: wire both `/api/map/chat` and `/api/chat` through harness, pass session_id. 3. Frontend shows only formalized reply. 4. Unit test with Qwen mocked. | `harness.py`, `app.py`, `chats.py`, `static\map.html`, `static\chat.html`, `test_ai08_session_memory.py` (new), `run_tests.py` |
| QM3b Conversation Recall ✅ | 1. `harness.answer` accepts `context` (recent conversation) and searches session history for relevant past turns. 2. If no session context exists at all, reply "the chat is empty — this is your first message". 3. Qwen answers from own knowledge given conversation history so it can recall past turns. 4. `app.py`: pass `chats.context(chat, message)` to `/api/chat` endpoint. 5. Unit test with Qwen mocked. | `harness.py`, `app.py`, `test_ai09_chat_recall.py` (new), `run_tests.py` |
| QM3c Always-On Process ✅ | 1. `harness.py`: always run all 6 steps on every reply (even when no note matches), return `process_steps` list with step/status/detail. 2. `app.py`: return `process_steps` in both `/api/map/chat` and `/api/chat` JSON responses. 3. Frontend (`map.html`, `chat.html`): show step indicator (Steps 1–6) updating as Qwen works through each step, then display only the final formalized answer. 4. Unit test with Qwen mocked. | `harness.py`, `app.py`, `static\map.html`, `static\chat.html`, `test_ai10_always_process.py` (new), `run_tests.py` |
| QM4.1 Raw turn storage ✅ built 2026-12-25 20:58 · manual passed 2026-12-25 21:45 | 1. `harness.py`: append user+assistant lines to `conversations/<session-id>/turns.jsonl` with `turn_number` + timezone-aware `created_at`; `_raw_turns()` reads them back in order. Existing session-note save unchanged. 2. Unit test with Qwen mocked. 3. Add suite to runner. | `harness.py`, `test_ai13_raw_memory.py` (new), `run_tests.py` |
| QM4.1b Normal replies ✅ built 2026-12-25 21:25 · manual passed 2026-12-25 21:45 | 1. `harness.py`: delete canned first-message branch — LLM replies normally with whatever history exists. 2. `notes.py`: `build_index()` skips `sessions/` and `conversations/` so chat turns are not searchable concepts. 3. Update QM3b fake/assertions (normal first reply + recall) and add QM4.1 search-isolation assertions. | `harness.py`, `notes.py`, `test_ai09_chat_recall.py`, `test_ai13_raw_memory.py` |
| QM4.2 / AI15 Raw recall ✅ built 2026-12-25 22:08 · run_tests.py passes (28 suites) | manual passed 2026-12-26 | 1. `harness.py`: `_session_history` reads paired user→assistant turns from `_raw_turns` in file order, legacy session-note fallback when no raw pairs. Session-note saving unchanged. 2. New test suite. 3. Add suite to runner. Full plan: `AI15-raw-recall_plan.md`. | `harness.py`, `test_ai15_raw_recall.py` (new), `run_tests.py` |

No new downloads: search uses what ships with Python. A small checking model is a later decision.

## Test
| Phase | Expected |
|---|---|
| QM1 | Notes save and reload; bad notes are rejected; search finds nested aspects |
| QM2 | Known concept answered from its note only; unknown concept answered from Qwen's own knowledge (no "not in my notes"); unverified notes labelled; `run_tests.py` passes |
| QM3 | Session memory tree auto-created; each turn saved as a concept note; process stored in note, frontend shows only formalized reply; `run_tests.py` passes |
| QM3b | First message in session → "the chat is empty — this is your first message"; Qwen recalls past turns from conversation history; `run_tests.py` passes |
| QM3c | All 6 steps run on every reply even with no matching note; `process_steps` returned with step/status/detail; frontend shows step indicator; `run_tests.py` passes |
| QM4.1 | Same question twice in one session → 4 lines in `turns.jsonl` (turns 1,1,2,2), nothing overwritten; lines come back in exact order with roles intact; a second session has its own separate file; unknown session reads as `[]`; existing QM3 session note still created; `run_tests.py` passes (27 suites) |
| QM4.1b | First message in a session gets a normal LLM reply (never "chat is empty"); second turn still recalls the first question; `notes.search` no longer returns saved chat/session notes but still finds real subject notes; `run_tests.py` passes (27 suites) |
| QM4.2 / AI15 | ✅ recall returns paired raw turns in chronological order even with session-note files deleted; legacy-only sessions still recall via fallback; orphan raw user line ignored; run_tests.py passes (28 suites) |
| All | `run_tests.py` passes |

## Manual Testing Instructions
Ask 10 questions before and after: 7 about noted concepts, 3 about unknown ones. Compare correctness and waiting time. Check `book-reader\data\notes\sessions\<session-id>\` to see auto-created notes.

**QM4.1 manual test (after build, needs approval first):** in one chat, ask "What is statistics?" twice, then a different question. Open `book-reader\data\notes\conversations\<session-id>\turns.jsonl`: expect 6 lines, turn numbers 1,1,2,2,3,3, both "What is statistics?" copies present, user/assistant roles alternating. Restart the server (`run` from `C:\Projects\Populate`), ask once more: expect a 7th/8th line continuing at turn 4 — proof nothing was overwritten and order survived restart. The chat window itself should look and behave exactly as before.

**QM4.1b manual test (after build, needs approval first):** restart the server (`run` from `C:\Projects\Populate`), start a brand-new chat, and type `whats good man` as the very first message — expect a normal reply, never "the chat is empty — this is your first message". Then type `hello` — expect a normal reply with no "This information is unverified" tacked on. Ask the same question twice — both replies normal, and neither canned sentence saved anywhere. (QM4.1's backend `turns.jsonl` log keeps appending from the second message of a chat-page conversation onward, as before.)

**QM4.2 manual test (after build, needs approval first):** restart the server (`run` from `C:\Projects\Populate`), continue tonight's chat (first logged question was "whats your name"), ask: "What was my first question in this chat?" - expect the reply to refer to that first logged question. To verify raw-only recall: delete the session-note files for a chat session - its turns must still be recalled from the raw log. The chat window itself should look and behave exactly as before.

## User Capabilities
Ask about your noted concepts and see which note the answer came from. The note tree lives at `book-reader\data\notes\` — visible to you at the backend as files, not exposed as a user screen. Every chat session creates its own session memory under `data/notes/sessions/<session-id>/`.

## Known limits
Code can check that an answer matches a note, not that the note is true. You confirm notes. Process steps are returned with every reply and shown in the chat UI as a step indicator (QM3c).

QM4.1 (planned): each turn is stored twice for now — old session concept note (still drives recall) plus the new raw `turns.jsonl` line. Recall switches to raw turns in QM4.2, after which the duplicate session-note save can be retired by a later approved plan. QM4.1b (planned 2026-12-25 21:11) additionally removes the canned first-message reply and excludes `sessions/`/`conversations/` from concept search, so saved chat turns can no longer be matched and repeated as notes; old session-note files stay on disk for per-session recall history.
