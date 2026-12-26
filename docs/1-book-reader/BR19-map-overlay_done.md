# Book Reader B13 — Reader Survives the Map

**Status:** built 12-24, tests passed 12-24 (19/19). Manual test pending.

## Summary
"Mental Map" now opens as a **full-screen overlay (iframe) inside the reader** — the reader page never unloads, so playback, AI cleanup progress and your reading position all keep running underneath. Closing the overlay (map's **Book Reader** menu link, **Esc**, or the `close-map` message) returns you exactly where you were. The iframe is created on first open and kept alive afterwards; direct `/map` visits still work standalone.

## Tests
New `test_br19_map_overlay.py`: overlay wiring in the reader, close-map wiring in the map, `href="/map"` preserved for standalone use. Esc-in-input guarded (typing in the chat box blurs instead of closing the map). **19/19 passed (12-24).**

## Files
- `static\index.html` (overlay CSS + markup, open/close, message listener, Esc branch in the global keydown handler)
- `static\map.html` (Book Reader link posts `close-map` when framed, document Esc handler with input exemption)
- `test_br19_map_overlay.py` (new), `run_tests.py` (+1 suite)

## What you can do
Start playback or AI cleanup → open the map → everything keeps running → close the map and you're back at the exact sentence you left.

## Known limits
While the overlay is open and focus is still in the parent, Space/←/→ still drive the reader underneath (harmless). Esc closes the map unless you're typing in an input (then it just blurs).
