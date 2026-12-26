# AI18 Componentialisation Engine — Completed Record

## Status
- **2026-12-26 15:31:** phase 1 built. Phases 2–3 (nested aspects, refinement wiring) not built — need approval.
- Decisions (user, 2026-12-26): both matchers, deterministic exact result wins on disagreement; aspects nest arbitrarily deep.

## What was built (phase 1)
- `component_placer.place(records, items, root, subject, embed)`: builds `[subject, concept]` note paths from AI17 components (reusing the store's merge with every occurrence location).
- Matching: exact normalized name (case/punctuation-insensitive) against `notes.build_index`, scoped to the subject. A match reuses the existing note's path and display name (refined in place, never duplicated).
- MiniLM: when `embed` is given, similarity ≥ 0.85 to an existing same-subject concept is recorded as a `possible_duplicate` hint in the new note. It never merges or moves anything — placement always follows the exact outcome.
- Idempotent reruns (hint preserved); notes stay `verified: false`, validated by `notes.py`.

## Tests and results
- `test_ai18_componentialisation.py`: **passed** (create; case-insensitive exact match reuses note; MiniLM-similar-but-not-exact creates a new note with hint and does not merge; rerun no-op).
- Full suite (`run_tests.py` via `.venv312`): **ALL 32 SUITES PASSED** (2026-12-26 15:31).

## Files changed
- `book-reader\component_placer.py` (new), `book-reader\test_ai18_componentialisation.py` (new), `book-reader\run_tests.py`.
- Docs: this record, `AI18-componentialisation-engine_plan.md`, `CBC PEDIGREE.md`, `CHANGELOG.md`.

## What the user can do
- Components now place into existing notes on exact name match instead of duplicating; near-duplicates are flagged, not merged. (Placement via `run_unit` wiring comes in phase 3.)

## Known limits
- Depth 2 only (phase 2 adds nested aspect child notes).
- 🧪 Manual test pending: AI18 phase 1 not yet manually tested by user (noted 2026-12-26 15:34; unit tests only).
- `run_unit` still saves via the AI17 store until phase-3 wiring.
- 🧪 Manual tests (AI17 phases 2–5) still pending (user: later today/tomorrow).

## Phase 2 (2026-12-26)
- Aspect components become child notes, to any depth; rerunning changes nothing.
- Files: `component_placer.py`, `test_ai18_componentialisation.py`.
- Tests: 32/32 suites passed.
- Limits: not yet wired into the AI17 run (phase 3); an existing note is overwritten, not merged, when its heading is processed again (phase 3).
