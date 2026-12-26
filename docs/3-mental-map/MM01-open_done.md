# Mental Map M1 — Open the Map

**Status:** built 12-23, tests passed 12-23. Manual test pending.

## Summary
A map page at `/map`, a "Mental Map" button in the reader header, and a link back. The page is a placeholder and follows the saved light theme.

## Tests
`test_mm01_map.py`: page loads, reader links to map, map links back. **Passed (12-23).**

## Files
- `static\map.html` (new)
- `static\index.html` (button)
- `app.py` (`/map` route)
- `test_mm01_map.py` (new), `run_tests.py`

## What you can do
Open the map from the reader and return.

## Known limits
No zoom or content yet. Returning reloads the reader, so it may ask you to resume.
