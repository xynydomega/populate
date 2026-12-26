# Mental Map — Build Plan

## Status
- **Phase:** M1–M4 unit tests passed (12-23); **manual tests passed 12-24 ("perfect for now")** — user wants updates later. Feature shell + manual population done.
- **⚠️ PENDING (user raised 12-23):** Topics should contain Concepts; the more concepts in a topic, the more it expands. Currently nodes are independent and fixed-size. Two open questions: (A) how a child gets a parent — click parent first vs parent dropdown, (B) when parent grows, do children push outward or just overlap. **Delete this block once resolved.**
- **Prerequisites:**
  - [x] Brief written (`docs\3-mental-map\MM00-brief.md`)
  - [x] User approves this plan
  - [x] User approves M2 steps
  - [x] User approves M3 steps
  - [x] User approves M4 steps

## Goal
A zoomable, cloudy map that starts **empty**. The user populates it with their own topics over time via the AI assistant. No sample data, no pre-seeded content. UI shell: hamburger menu, search, chat input.

## Build Plan
One phase at a time, stopping for testing and approval.

| Phase | Steps | Files |
|---|---|---|
| M1 Open ✅ | Add the map page, a route, a button in the reader and a way back | `static\map.html` (new), `static\index.html`, `app.py` |
| M2 Zoom ✅ | Full-screen map area, drag pan, wheel/pinch zoom, drifting clouds | `static\map.html`, `test_mm01_map.py` |
| M3 Shell ✅ | 1. Hamburger menu top-left next to title — dropdown with: Book Reader, Topics (highest-level node), Recent topics, AI assistant chat, Activities, Tracker. 2. Search bar top-right. 3. Chat input pill at bottom centre. 4. Map stays empty — no sample content. 5. Extend `test_mm01_map.py`. | `static\map.html`, `test_mm01_map.py` |
| M4 Manual ✅ | 1. Click/tap empty map space → inline prompt to name a node and pick its type. 2. Node types by size: **Topic** (biggest) → smaller levels below it. 3. Nodes render as **circles with words** — no SVGs. 4. Nodes are draggable, persist in `localStorage`. 5. Add **Organise** item to hamburger (placeholder for AI organise). 6. User creates **Populate** as the first topic, then concepts inside it. 7. Extend `test_mm01_map.py`. | `static\map.html`, `test_mm01_map.py` |

**Removed:** old M3 (sample island PHY 101 / Authority) and old M4 (Orbit/Street/Museum) — cancelled by user 12-23. Sample data is not wanted.

**Deferred:** AI hidden parts (Identity, Attributes, Aspects, Behaviour, Purpose) — model exists, user fills them manually for now. AI auto-organise — placeholder only in M4.

## Test
`test_mm01_map.py`, extended each phase and added to `run_tests.py`.

| Phase | Expected |
|---|---|
| M1 | Map page loads; links work both ways |
| M2 | Map area present; pan/zoom handlers present; cloud elements present |
| M3 | Hamburger button, dropdown items, search bar, chat input pill present; no sample content |
| M4 | Click empty space opens create-node prompt; circles with words render; Organise in menu; Populate topic can be created |

**M1–M4 tests passed 12-23.**

**M1–M3 tests passed 12-23.**

## Manual Testing Instructions
Prerequisite: the app running via `.\run` from Populate root.
1. Open the map from the reader, then go back.
2. Drag and zoom with a mouse, then on a phone.
3. Hamburger opens: Book Reader, Topics, Recent topics, AI assistant chat, Activities, Tracker.
4. Search bar visible top-right.
5. Chat input pill visible at bottom.
6. Map is empty — only clouds.
7. Click empty space → name a node, pick type, it appears as a circle.
8. Create **Populate** as first Topic; add concepts inside.
9. Hamburger shows **Organise**.

## User Capabilities
Open an empty cloudy map, navigate the shell, create nodes by clicking empty space, build out Populate and its concepts as circles with words, drag them around, and see Organise in the menu.
