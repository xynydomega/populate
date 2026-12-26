# Qwen Chat C2b - History Side Panel

**Built:** 2026-12-25 (approved 2026-12-25). Tests pass.

## Summary
Chat history leaves the hamburger menu and now lives in a left side panel (`#sidebar`), opened by a header `#historyBtn` toggle. The hamburger keeps only nav items (Book Reader, Mental Map, placeholders). Panel slides in from the left, hides by default, and closes when a chat is opened. All history actions (list, reopen, rename, delete) keep working via the same API calls.

## Tests
`test_ai05_chat_history.py` passed; `test_ai04_chat_room.py` passed; chat suites in `run_tests.py` pass. (Full runner stops at `test_au01_kokoro_voices.py` due to kokoro not installed in this env — pre-existing, unrelated.)

## Files changed
`static\chat.html` (sidebar + toggle button, history moved out of `#menu`), `test_ai05_chat_history.py` (asserts panel outside menu).

## What the user can do
Open the chat page, press the **History** button to slide in the left history panel, list/reopen/rename/delete past chats; press again or open a chat to close it.

## Known limits
Same as C2: manual button clicks in a browser not yet tried; C3 (memory notes) not yet started.
