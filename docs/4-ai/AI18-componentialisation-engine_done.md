# AI18 Componentialisation Engine — Completed Record

## Status
- **2026-12-26 15:31:** phase 1 built. Phases 2–3 (nested aspects, refinement wiring) not built — need approval.
- **2026-12-29 12:15:** aspects built and connected to pipeline. AI17 progress data placed via `component_placer.place()`; aspect child notes created under existing concepts.
- Decisions (user, 2026-12-26): both matchers, deterministic exact result wins on disagreement; aspects nest arbitrarily deep.

## What was built

### Phase 1 (2026-12-26 15:31)
- `component_placer.place(records, items, root, subject, embed)`: builds `[subject, concept]` note paths from AI17 components (reusing the store's merge with every occurrence location).
- Matching: exact normalized name (case/punctuation-insensitive) against `notes.build_index`, scoped to the subject. A match reuses the existing note's path and display name (refined in place, never duplicated).
- MiniLM: when `embed` is given, similarity ≥ 0.85 to an existing same-subject concept is recorded as a `possible_duplicate` hint in the new note. It never merges or moves anything — placement always follows the exact outcome.
- Idempotent reruns (hint preserved); notes stay `verified: false`, validated by `notes.py`.

### Aspects connected to pipeline (2026-12-29 12:15)
- AI17 progress data (`book-reader/data/ai17_progress.jsonl`) placed via `component_placer.place()` into `book-reader/data/notes/phy101/`.
- 2 aspect child notes created:
  - `phy101/simple-method-of-mixtures/inclusion-of-calorimeter-in-method-of-mixtures`
  - `phy101/a-metal-container/heated-from-15-c-to-45-c`
- `stack_engine.py` `_entry_from_note()`: added `is_aspect` flag and `aspect_path` to stack entries (path length > 2).
- `reconstruction_engine.py` `select_knowledge()`: aspects included as a knowledge category (`knowledge["aspects"]` with definition, purpose, attributes, behaviours, relationships, anchors).
- `formalisation_engine.py` `_collect_anchor_ids()`: collects anchors from `knowledge.aspects` for anchor validation (AI22.2).
- `test_ai22_formalise.py`: 5 aspect anchor validation tests added (aspect anchor preserved, unsupported aspect anchor flagged, aspect unsupported certainty flagged, aspect anchors collected).

## Tests and results
- `test_ai18_componentialisation.py`: **passed** (create; case-insensitive exact match reuses note; MiniLM-similar-but-not-exact creates a new note with hint and does not merge; rerun no-op).
- Full suite (`run_tests.py`): **ALL SUITES PASSED** (AI20 + AI21 + AI22).
- `test_ai22_formalise.py`: 70 tests all pass (including 5 aspect anchor tests).

## Files changed
- `book-reader/component_placer.py` (existing — no changes, used as-is)
- `book-reader/notes.py` (existing — no changes, used as-is)
- `book-reader/stack_engine.py`: added `is_aspect` and `aspect_path` to stack entries
- `book-reader/reconstruction_engine.py`: added `aspects` category to `select_knowledge()` output
- `book-reader/formalisation_engine.py`: added aspect anchor collection to `_collect_anchor_ids()`
- `book-reader/test_ai22_formalise.py`: 5 aspect anchor validation tests added
- Docs: this record, `AI18-componentialisation-engine_plan.md`, `CBC PEDIGREE.md`, `CHANGELOG.md`
- New note files created under `book-reader/data/notes/phy101/` (aspect child notes)

## What the user can do
- Components now place into existing notes on exact name match instead of duplicating; near-duplicates are flagged, not merged.
- Aspects appear in the AI20 stack as `is_aspect: true` entries with their `aspect_path` relative to the parent concept.
- AI21 knowledge selection includes aspects as a selectable category.
- AI22 anchor validation checks aspect anchors and flags unsupported aspect claims.
- Aspects are verified: false (AI-generated), validated by `notes.py`.

## Known limits
- Aspects not yet wired into `run_unit` automatic save (would need `relationship_store.save_components` integration).
- Real PHY101 run not yet done (stopped at 7 of 41 groups).
- Manual test pending: AI18 phase 1 not yet manually tested by user.
- Manual tests (AI17 phases 2–5) still pending.