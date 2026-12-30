# Mental Map MM05 — AI Zoom Detail Done Record

**Status:** Built 2026-12-29 15:55; all tests pass.
**Build plan:** `docs/3-mental-map/MM05-ai-zoom_plan.md`
**Roadmap:** N/A (single-phase feature)

## What was built

### Phase 1 — Zoom Detail Levels (map.html)
- Added `--aspect` CSS color and `.node.aspect` size (60px)
- Added `data-level` attribute to rendered nodes (topic=1, concept=2, aspect=3, detail=4)
- Added `updateNodeVisibility()` — hides nodes above current zoom level via `.node.hidden`
- Updated `apply()` — calls `updateNodeVisibility()` and shows zoom level label (e.g. "75% · Topics + Concepts")
- Added `#nodeActions` panel — appears when a stack node is selected, with "Ask AI about this" button
- Added Aspect type button to create panel
- Stack nodes are selectable (click → nodeActions panel); local user-created nodes remain draggable

### Phase 2 — AI Stack API (app.py)
- Added `/api/map/stack` GET endpoint
- Builds AI20 stack via `stack_engine.build_stack()`
- Groups entries into 4 levels:
  - Level 1: topics (depth ≤1)
  - Level 2: concepts (depth 2)
  - Level 3: aspects (depth 3, `is_aspect=true`)
  - Level 4: details (attributes, behaviours, purposes from all entries)
- Each node: id, label, type, level, concept_path, definition, purpose, anchors, verified, behaviours, attributes
- Returns counts per level

### Phase 3 — AI Reconstruction on Map (app.py + map.html)
- Added `/api/map/chat-node` POST endpoint
- Builds stack for node's concept path
- Runs AI21 `reconstruct()` + AI22 `formalise()` (structural, anchor, consistency, bounded retry, memory commit, delivery)
- Frontend: `selectNode()` / `deselectNode()` / `askAiAboutNode()` — click stack node → ask AI → verified reply shown in chatReply

## Tests

- `book-reader/test_mm02_zoom_detail.py` — 4 tests, all pass:
  - Stack endpoint returns levels 1-4 with correct counts
  - Aspect nodes appear at level 3
  - Detail nodes appear at level 4
  - All nodes have required fields (id, label, type, level)
- `test_mm01_map.py` — 16 existing tests, all pass (no regressions)
- All AI tests (AI20, AI21, AI22) pass — no regressions
- Registered in `book-reader/run_tests.py`

## Files changed

- `book-reader/static/map.html` — aspect CSS, node level attribute, zoom visibility, nodeActions panel, selectNode/askAiAboutNode, loadStackNodes
- `book-reader/app.py` — `/api/map/stack` GET endpoint, `/api/map/chat-node` POST endpoint
- `book-reader/test_mm02_zoom_detail.py` — new: 4 zoom detail tests
- `book-reader/run_tests.py` — registered test_mm02_zoom_detail.py
- `docs/3-mental-map/MM05-ai-zoom_plan.md` — new: build plan
- `docs/3-mental-map/MM05-ai-zoom_done.md` — new: this record
- `CBC PEDIGREE.md` — pedigree tree + history updated
- `CHANGELOG.md` — new entry

## What the user can do

- Zoom in/out on the mental map: Z1 (topics) → Z2 (+concepts) → Z3 (+aspects) → Z4 (+details)
- Stack nodes auto-load from AI20 memory tree on page load
- Click a stack node → "Ask AI about this" → AI21 reconstructs + AI22 validates → verified answer displayed
- Local user-created nodes remain draggable and editable

## Known limits
- Stack nodes are read-only (no edit/delete via nodeActions)
- AI chat requires Groq API key (503 if unavailable)
- Stack data loads once on page load; no live refresh when notes change

## Approval
**Approved:** 2026-12-29 12:40 (user: "Approved").
**Built:** 2026-12-29 15:55.
