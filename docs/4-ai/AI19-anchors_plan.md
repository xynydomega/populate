# AI19 Anchors - Build Plan

## Status
- **2026-12-26 20:17:** planned. **Approved 2026-12-26 (user said "approved").** Code phase 1 approved 2026-12-26 20:20. Phase 2 approved 2026-12-26 20:22. Phase 3 approved 2026-12-26 20:25.
- **2026-12-26 20:20: phase 1 built.** `anchors.py` records book anchors to `data/notes/_anchors/anchors.jsonl` (idempotent). Wired from `component_placer.place()` after save. Tests: `test_ai19_anchors.py` PASS; `test_ai18_componentialisation.py` PASS.
- **2026-12-26 20:22: phase 2 built.** `anchors_for_note(path)` and `notes_for_fragment(sentence_id)` added; missing note/fragment raises `ValueError`. Tests: `test_ai19_anchors.py` PASS.
- **2026-12-26 20:25: phase 3 built.** `record_chat_anchor(...)` stores chat fragment anchors (`turn_id,message_role,start,end,turn_fragment_id`); `notes_for_fragment` resolves chat turn ids too. Tests: `test_ai19_anchors.py` PASS. No harness/chat wiring yet (call sites can use API when needed).

## Goal
Make every saved memory component traceable to its exact source fragment, both ways (note <-> source).

## Cause
AI17/AI18 store traceability inside notes (`source`, `ai17_components[].sentence_ids/occurrences`), but there is no standalone anchor record, no char-span offsets, and no reverse lookup (source fragment -> notes). Harness "Anchor" step is different (lists note relationships).

## Build Plan (one phase at a time)

| Phase | Steps | Files |
|---|---|---|
| 1 Book anchors | On component save/place emit anchor record: `anchor_id, note_path, component_kind, component_text, fragment{book,chapter,page,sentence_id,text,start,end}`. `start/end` = offsets in stored sentence text (matched span; 0..len fallback documented). Save as JSONL/index under `data/notes/_anchors/` (no `concept.json` schema change). Rerun idempotent (no duplicates). | `anchors.py` (new), `component_placer.py` or `relationship_store.py` (call after place/save) |
| 2 Two-way lookup | `anchors_for_note(path)` and `notes_for_fragment(sentence_id_or_fragment_id)`. Reject missing note/source. | `anchors.py` |
| 3 Chat anchors | Extend anchors to chat turns: `turn_id, message_role, start, end` from raw `turns.jsonl`; same lookup API. | `anchors.py`, `harness.py` / chat store wiring (only if listed at build time) |

Tests: `test_ai19_anchors.py` (new), added to `run_tests.py`. If another file needs changing, stop and ask.

## Test
| Phase | Expected |
|---|---|
| 1 | Anchor created per saved component; offsets valid within fragment text; rerun creates no duplicates |
| 2 | note -> anchors resolves; fragment/sentence -> notes resolves; missing note/source rejected |
| 3 | Chat-turn anchor stores turn_id/role/start/end and resolves both ways |

## Manual Testing
Run placement on a unit, then inspect `data/notes/_anchors/` and confirm a note points back to the exact book sentence and the sentence points back to the note.

## User Capabilities
Click/inspect a note and see the exact source fragment it came from; find which notes a source fragment produced.

## Depends on
AI18 phase 3 (refinement + duplicates) for stable placement targets.

## Later
UI surfacing of anchors in reader/map/chat.
