# Mental Map MM06 — AI Map Generation Plan

## Status
- **Created:** 2026-12-29 16:30
- **Approved:** 2026-12-29 17:02 (user: "Approve")
- **Built:** 2026-12-29 17:05
- **Dependency:** Mental Map M1-M5 complete, AI21 Reconstruction Engine complete, AI22 Formalisation Engine complete

## Goal

User picks a topic + source material → AI runs the six learning processes (Identify → Componentialise → Anchor → Stack → Reconstruct → Formalise) → creates a mental map on the screen.

## Build Plan

| Phase | Steps | Files |
|-------|-------|-------|
| **1 · Generate endpoint** | Add `/api/map/generate` POST endpoint. Takes topic + source_text. Uses Groq to break down source into concepts, aspects, attributes, behaviours, purposes. Returns map nodes grouped by level. | `book-reader/app.py` |
| **2 · Generate UI** | Add `#generatePanel` to map.html with topic input, source textarea, generate button, status display. Add "Generate AI Map" button to hamburger menu. Add `renderAIGeneratedNodes()` to render AI nodes on map. AI nodes marked with `fromAI: true` and `ai-created` CSS class (distinct visual styling). | `book-reader/static/map.html` |
| **3 · Tests + Docs** | Add `test_mm03_ai_map_gen.py` — 5 tests (levels, node fields, empty topic, empty source, AI nodes marked). Register in `run_tests.py`. Update docs. | `book-reader/test_mm03_ai_map_gen.py`, `book-reader/run_tests.py`, docs |

## Tests

| Test | Expected |
|------|----------|
| Generate endpoint returns levels | `counts` dict with keys 1-4, topic node at level 1 |
| Concept nodes at level 2 | All level-2 nodes are type "concept" |
| Aspect nodes at level 3 | All level-3 nodes are type "aspect" |
| Detail nodes at level 4 | All level-4 nodes are type "detail" |
| All nodes have required fields | `id`, `label`, `type`, `level` present |
| Empty topic → 400 | Status 400 |
| Empty source → 400 | Status 400 |
| AI nodes marked | `fromAI: true` on all generated nodes |

## User Capabilities

- Click "Generate AI Map" in hamburger menu
- Enter a topic and paste source material
- Click Generate → AI breaks down the source into a mental map
- AI-generated nodes appear on the map (visually distinct with glow)
- Zoom in/out to see increasing detail (topics → concepts → aspects → details)
- AI nodes are draggable and editable like user-created nodes

## Depends on
- AI20 Stack Engine (complete)
- AI21 Reconstruction Engine (complete)
- AI22 Formalisation Engine (complete)
- Mental Map M1-M5 (complete)
- Groq API key (required for AI breakdown)

## Out of scope
- No SVGs (circles with words only, per brief)
- No pre-seeded content
- No automatic saving of generated maps to persistent storage (localStorage only)
- No multi-chunk processing (single source text per generation)

## Approval
**Approved:** 2026-12-29 17:02 (user: "Approve").
**Built:** 2026-12-29 17:05.
