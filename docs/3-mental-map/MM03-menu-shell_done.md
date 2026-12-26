# Mental Map M3 — UI Shell

**Status:** built 12-23, tests passed 12-23. Manual test pending.

## Summary
Hamburger menu top-left (Book Reader, Topics, Recent topics, AI assistant chat, Activities, Tracker). Search bar top-right. Chat input pill bottom centre. Map stays empty — only clouds.

## Tests
`test_mm01_map.py` extended: menu button + all six dropdown items, search input, chat pill/input/send, no sample content (PHY 101 / Authority / jurisdiction absent). **Passed (12-23).** Full suite 16/16.

## Files
- `static\map.html` (header, dropdown, search, chat pill)
- `test_mm01_map.py` (M3 assertions)

## What you can do
Open the menu, see all six options, find the search bar, type in the chat pill. Map is bare.

## Known limits
Menu items are links/placeholders — not wired yet. Chat pill clears on submit but has no backend. Search does nothing yet.
