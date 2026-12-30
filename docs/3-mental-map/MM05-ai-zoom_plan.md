# Mental Map MM05 — AI Zoom Detail Plan

## Status
- **Created:** 2026-12-29 15:55
- **Approved:** 2026-12-29 12:40 (user: "Approved")
- **Built:** 2026-12-29 15:55
- **Dependency:** AI20 Stack Engine complete, AI21 Reconstruction Engine complete, AI22 Formalisation Engine complete, Mental Map M1-M4 complete

## Goal

Make the Mental Map present the AI20 stack as a **zoomable memory tree** where increasing zoom reveals increasing detail:

| Zoom Level | What Shows | Node Size |
|-----------|-----------|-----------|
| Z1 (zoomed out) | Topics only | Largest circles |
| Z2 | Topics + Concepts | Medium circles |
| Z3 | Topics + Concepts + Aspects | Small circles |
| Z4 (zoomed in) | All levels + Attributes, Behaviours, Purposes, Relationships | Smallest detail nodes |

The user can click a stack node to ask the AI about it — AI21 reconstructs from the node's knowledge, AI22 validates before delivery.

## Build Plan

| Phase | Steps | Files |
|-------|-------|-------|
| **1 · Zoom Detail Levels** | Add `aspect` CSS color and `.node.aspect` size. Add `data-level` attribute to nodes. Add `updateNodeVisibility()` that hides nodes above current zoom level. Update `apply()` to call `updateNodeVisibility()`. Update `zoomLabel` to show zoom level label. | `book-reader/static/map.html` |
| **2 · AI Stack API** | Add `/api/map/stack` endpoint to `app.py`. Serves AI20 stack entries grouped by levels 1-4 (topics/concepts/aspects/details). Includes definition, purpose, anchors, behaviours, attributes per node. | `book-reader/app.py` |
| **3 · AI Reconstruction on Map** | Add `/api/map/chat-node` endpoint — builds stack for node concept, runs AI21 reconstruction + AI22 formalisation (structural, anchor, consistency, bounded retry, memory commit, delivery). Frontend: add `#nodeActions` panel, `selectNode()`/`deselectNode()`, `askAiAboutNode()` fetch to `/api/map/chat-node`. Stack nodes are selectable (not draggable); local nodes remain draggable. | `book-reader/app.py`, `book-reader/static/map.html` |
| **4 · Tests + Docs** | Add `test_mm02_zoom_detail.py` — stack level tests, aspect visibility, detail visibility, node fields. Register in `run_tests.py`. Update `docs/3-mental-map/MM05-ai-zoom_plan.md`, `docs/3-mental-map/MM05-ai-zoom_done.md`, `CBC PEDIGREE.md`, `CHANGELOG.md`. | `book-reader/test_mm02_zoom_detail.py`, `book-reader/run_tests.py`, docs |

## Tests

| Test | Expected |
|------|----------|
| Stack endpoint returns levels 1-4 | `counts` dict with keys 1-4 |
| Aspect nodes at level 3 | Aspect type nodes have `level: 3` |
| Detail nodes at level 4 | Detail type nodes have `level: 4` |
| All nodes have required fields | `id`, `label`, `type`, `level` present |

## User Capabilities

- Zoom in/out on the mental map to reveal increasing detail (topics → concepts → aspects → details)
- Stack nodes auto-loaded from AI20 memory tree on page load
- Click a stack node → "Ask AI about this" button → AI21 reconstructs from stack knowledge, AI22 validates, returns verified answer
- Local user-created nodes remain draggable; stack nodes are selectable only

## Depends on
- AI20 Stack Engine (complete) — provides `build_stack()`
- AI21 Reconstruction Engine (complete) — provides `identify_intent`, `select_knowledge`, `order_response`, `generate_candidate`, `resolve_continuity`, `reconstruct`
- AI22 Formalisation Engine (complete) — provides `validate_structure`, `validate_anchors`, `validate_consistency`, `decide_validation`, `repair_candidate`, `run_bounded_retry`, `commit_memory`, `deliver_response`, `formalise`
- Mental Map M1-M4 (complete) — provides map UI shell, zoom/pan, node creation

## Out of scope
- No SVGs (circles with words only)
- No pre-seeded content (user-created nodes only; stack nodes loaded on demand)
- No AI auto-organise (placeholder only)

## Approval
**Approved:** 2026-12-29 12:40 (user: "Approved").
**Built:** 2026-12-29 15:55.
