# Mental Map MM06 — AI Map Generation Done Record

**Status:** Built 2026-12-29 17:05; all tests pass.
**Build plan:** `docs/3-mental-map/MM06-ai-map-gen_plan.md`
**Roadmap:** N/A (single-phase feature)

## What was built

### Endpoint: `/api/map/generate` (app.py)
- POST endpoint accepting `{ topic, source_text }`
- Uses Groq (`cleanup.converse`) to break down source text into map components
- Prompt asks AI to output CONCEPT/ASPECT/ATTRIBUTE/BEHAVIOUR/PURPOSE structure
- Parses AI output into map nodes grouped by level:
  - Level 1: topic (1 node)
  - Level 2: concepts
  - Level 3: aspects
  - Level 4: details (attributes, behaviours, purposes)
- Returns `{ topic, levels, counts, total_nodes }`

### Frontend: `map.html`
- Added `#generatePanel` with topic input, source textarea, generate button, status display
- Added "Generate AI Map" button to hamburger menu (`menu-generate-map`)
- Added `renderAIGeneratedNodes()` — renders AI nodes on map at scattered positions
- AI nodes marked with `fromAI: true` and `ai-created` CSS class (distinct glow border)
- AI nodes are draggable, editable, persist in localStorage like user nodes
- Zoom levels apply to AI nodes (detail visible at Z4)

### Tests
- `book-reader/test_mm03_ai_map_gen.py` — 5 tests, all pass:
  - Generate endpoint returns levels 1-4 with correct counts
  - All nodes have required fields (id, label, type, level)
  - Empty topic → 400
  - Empty source → 400
  - AI nodes marked with fromAI=true
- `test_mm01_map.py` — 16 existing tests, all pass
- `test_mm02_zoom_detail.py` — 4 existing tests, all pass
- All AI tests (AI20, AI21, AI22) pass — no regressions
- Registered in `book-reader/run_tests.py`

## Files changed

- `book-reader/app.py` — new: `MapGenerateRequest` model, `/api/map/generate` POST endpoint
- `book-reader/static/map.html` — generate panel CSS/HTML, genMapBtn handler, renderAIGeneratedNodes, ai-created CSS class
- `book-reader/test_mm03_ai_map_gen.py` — new: 5 tests
- `book-reader/run_tests.py` — registered test_mm03_ai_map_gen.py
- `docs/3-mental-map/MM06-ai-map-gen_plan.md` — new: build plan
- `docs/3-mental-map/MM06-ai-map-gen_done.md` — new: this record
- `CBC PEDIGREE.md` — pedigree tree + history row updated
- `CHANGELOG.md` — new entry

## What the user can do

- Click "Generate AI Map" in hamburger menu
- Enter a topic and paste source material
- Click Generate → AI breaks down the source into a mental map (concepts, aspects, attributes, behaviours, purposes)
- AI-generated nodes appear on the map with distinct glow styling
- Zoom in/out to see increasing detail
- AI nodes are draggable and editable

## Known limits
- Requires Groq API key (503 if unavailable)
- AI breakdown is a single LLM call; complex sources may need chunking
- No persistent storage of generated maps beyond localStorage
- AI parsing relies on structured output format; malformed AI output may skip nodes

## Approval
**Approved:** 2026-12-29 17:02 (user: "Approve").
**Built:** 2026-12-29 17:05.
