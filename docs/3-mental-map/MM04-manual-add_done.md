# Mental Map M4 — Manual Population

**Status:** built 12-23, tests passed 12-23. Manual test pending.

## Summary
Click empty map space → panel to name a node and pick type (Topic 120px, Concept 80px, Detail 50px). Circles with words. Drag to move, double-click to rename/delete. Saved in `localStorage`. **Organise** added to hamburger as AI placeholder.

## Tests
`test_mm01_map.py` extended: create panel, three type buttons + sizes, drag/persistence, edit/delete, Organise in menu. **Passed (12-23).** Full suite 16/16.

## Files
- `static\map.html` (nodes, create/edit panels, Organise)
- `test_mm01_map.py` (M4 assertions)

## What you can do
Click empty space → create **Populate** as Topic → add Concepts and Details → drag them → double-click to edit/delete. Reload keeps them.

## Known limits
No parent/child links between nodes yet. Organise is a placeholder. Nodes are per-browser (`localStorage`), not server-side.
