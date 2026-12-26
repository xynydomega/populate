# Qwen Chat — Build Plan

## Status
- **2026-12-25:** planned. Approved 2026-12-25 (C1).
- **2026-12-25:** C1 built, 21/21 suites passed. Manual test pending. C2, C3 need approval.
- **2026-12-25:** C2b built and approved 2026-12-25; history side panel done, tests pass (`test_ai05_chat_history.py`, `test_ai04_chat_room.py`).


## Goal
A traditional chat page for Qwen. Conversations are saved and are still there when you come back.

## Build Plan
One phase at a time.

| Phase | Steps | Files |
|---|---|---|
| C1 Chat | 1. Page at `/chat`: message list, text box, Send, New chat. 2. Save each conversation. 3. Send Qwen the last 6 messages. 4. Link to it from the reader header. | `static\chat.html` (new), `chats.py` (new), `app.py`, `cleanup.py`, `static\index.html`, `test_ai04_chat_room.py` (new), `run_tests.py` |
| C2 History | List, reopen, rename and delete past chats | `static\chat.html`, `chats.py`, `app.py`, tests |
| C3 Notes | Add matching notes from the memory tree (replaces QM2 for this page) | `app.py`, `cleanup.py`, tests |

- Chats are saved in `data\chats\`.
- Uses its own general chat instructions, not the short map-reply limit.
- No downloads. No voice in this phase. Replies appear when complete, not word by word.

## Test (C1)
Model mocked: a message and reply are saved and reload; only the last 6 messages are sent; empty message rejected; model off shows a clear error; `run_tests.py` passes.

## Manual Testing Instructions
1. Run the app and open Chat.
2. Ask something, then say "explain that again".
3. Close the browser, reopen: the conversation is still there.
4. Press New chat: it starts empty.

## User Capabilities
Hold a normal back-and-forth conversation with Qwen and come back to it.

## C2 scope, approved 2026-12-25 (user request)
1. Past chats: list, reopen, rename, delete.
2. Chat page: replace the Reader button with a hamburger menu (same items as the map, plus Mental Map).
3. Map menu "AI assistant chat" opens the chat room; that item is absent from the menu inside the chat room.

Files: `static\chat.html`, `static\map.html`, `chats.py`, `app.py`, `test_ai05_chat_history.py` (new), `run_tests.py`.

**2026-12-25:** C2 built, 22/22 suites passed. Manual test pending.

## C2b scope, approved 2026-12-25 (user request)
Chat history leaves the hamburger menu and becomes a left side panel, toggled by a header button (user picked toggle over always-visible, 2026-12-25).

Done 2026-12-25:
1. Removed the "Past chats" label and `#history` list from `#menu`; hamburger keeps nav items only (Book Reader, Mental Map, placeholders).
2. Added header button `#historyBtn` that opens/closes left side panel `#sidebar` containing `#history`.
3. Panel: fixed left, below the header, ~300px wide, hidden by default; closes when a chat is opened, same as the menu.
4. `openChat`, `renameChat`, `deleteChat`, `loadList` unchanged (same API calls).
5. Test: `test_ai05_chat_history.py` asserts `#sidebar` exists, `#history` sits outside `#menu`; `run_tests.py` chat suites pass.

Files: `static\chat.html`, `test_ai05_chat_history.py`, this file, `CBC PEDIGREE.md`.
