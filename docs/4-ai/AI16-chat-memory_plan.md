# AI16 Chat Memory Consolidation - Build Plan

## Status
- **2026-12-25:** revisions 1-4 per user; revision 4 approved.
- **2026-12-25:** revision 5 (planning redone at user's request). **Needs approval again. Nothing built.**
- **Approved 2026-12-25 (revision 6).**
- **2026-12-25:** built and records migrated (2 logs, verified). NOT complete: `test_ai09_chat_recall.py` and `test_ai15_raw_recall.py` expect the old behaviour and are not on the file list; waiting for approval to update them.
- **2026-12-25:** revision 6: only checkable things are searched by default. Needs approval.

## Goal
One store for chat memory (chat JSON), with the whole history searchable.

## Rules
1. Chat JSON is the only chat store. No new `turns.jsonl`.
2. Every message has `role`, `content`, `at`, `created_at`, `session_id`, `turn_number`. A turn = one message plus its reply.
3. The prompt always has the last 6 turns plus the new message.
4. **Checkable things are searched:** facts in source material (saved books and notes) and words the user said. There is a right and a wrong answer.
5. **Qwen's own explanations, opinions and concessions are not searched**, unless the user asks ("you said", "your example", "explain that again") or the message follows up on one that is no longer in the last 6 turns.
6. Code rules, with no model call, only decide whether rule 5 applies and whether the message asks for a checkable fact. When unsure, search the checkable things.
7. Search the whole history, matching whole words and ignoring common ones. This chat first, then other chats.
8. Every result is labelled `source`, `you said` or `Qwen said` (not verified). Source beats the others if they disagree.
9. Checkable question with no match: say it was not found in your books or chats. Any answer from general knowledge is labelled unverified. Never invent a source or a quote.

## Build Plan

| Step | Do | Files |
|---|---|---|
| 0 | User copies `book-reader\data` somewhere safe and commits code | none |
| 1 | Migrate: add missing log records to chat JSON (create the chat if missing), no duplicates, add the fields in rule 2. Check every log record is present, then move logs to an archive folder. If any check fails, move nothing | `migrate_ai16.py` (new) |
| 2 | Save the new fields; change history from 6 messages to 6 turns; add search | `chats.py` |
| 3 | Stop writing and reading raw logs; add rules 4-9 and search (chats, notes, saved book text) to the loop | `harness.py`, `db.py` (read-only book search) |
| 4 | Save map chat in chat JSON | `app.py` |
| 5 | Add tests; update old tests that expect raw logs or 6 messages | `test_ai16_chat_memory.py` (new), `test_ai13_raw_memory.py`, `test_c1_chat` equivalent, `run_tests.py` |

If another file needs changing, stop and ask. Session-note folders are unchanged.

## Test

| Case | Expected |
|---|---|
| "What was my first question in this chat?" | Finds turn 1 |
| Recall something 20+ turns back | Found |
| "explain that again" | Recent turns used |
| "hello there" | Normal reply, no "not found" |
| A fact stated in a saved book | Found, labelled `source` |
| Only Qwen's earlier explanation matches | Left out, unless asked for |
| "you said ... earlier" | Qwen's reply found, labelled not verified |
| Recall with no match | Says not found |
| Match only in another chat | Labelled with that chat |
| Migration run twice | No duplicates, nothing lost |
| Map chat message | Saved in chat JSON |
| All suites | Pass |

## Manual Testing
1. After migration, open an old chat: all messages are there.
2. Ask for your first question in a long chat.
3. Say "hello there": normal reply.
4. Send a map chat message and check it is remembered.

## User Capabilities
Qwen follows the conversation and can look up anything said earlier.

## Step 6, approved 2026-12-25 (user request)
1. `harness.py`: stop writing turn notes.
2. Update tests that expect the old storage: AI09, AI15, AI13, and AI08 if it fails.
3. Run all suites, write the completion record.

**2026-12-25:** step 6 done except one test: `test_ai10_always_process.py` still expects turn notes and is not on the approved list. Completion record waits for it.

**2026-12-25:** AI10 update approved; 29/29 suites passed. Built; manual test passed 2026-12-26.
