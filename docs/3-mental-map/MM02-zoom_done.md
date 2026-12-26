# Mental Map M2 — Zoom + Clouds

**Status:** built 12-23, tests passed 12-23. Manual test pending.

## Summary
Full-screen map area under the header. Drag to pan (mouse and touch), wheel and pinch to zoom with 30%–400% limits, zoom buttons and percentage label. Fourteen decorative clouds drift slowly. Light/dark theme respected.

## Tests
`test_mm01_map.py` extended: map area/world present, pointer/wheel/pinch handlers, zoom buttons, clouds spawned. **Passed (12-23).** Full suite 16/16.

## Files
- `static\map.html` (pan, zoom, clouds)
- `test_mm01_map.py` (M2 assertions)

## What you can do
Drag to move the map, scroll or pinch to zoom, watch clouds drift.

## Known limits
No content yet — empty world with clouds only. Content arrives in M3.
