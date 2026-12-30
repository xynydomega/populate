# AI20 Stack Engine — Completed Record (Phases 1–3)

**Status:** phases 1–3 built 2026-12-28 19:45; unit tests pass; full suite **37/37** PASSED 2026-12-28 19:45.
**Phase:** AI20.1–6 complete ✅ (retrieval, merge, anchors, relationships, contradictions, revisions)
**Build plan:** `docs\4-ai\AI20-stack-engine_plan.md`
**Roadmap:** `docs\4-ai\AI20-stack-engine_roadmap.md`

## What was built

### Phase 1 (AI20.1) — built 2026-12-27 21:45
`build_stack(root, subject=None, concept=None)` — read-only retrieval of notes + anchors into a stack object. Idempotent pure read; never writes `concept.json`.

### Phase 2 (AI20.2–4) — built 2026-12-28 15:52
Added `merge_entry(stack, contribution)`:
- Matches a contribution to an existing stack entry by normalised concept path (exact match wins; deterministic).
- If no match: appends a new entry with definition, attributes, behaviours, purpose, relationships, anchors, verified flag.
- If match: definition refined if empty; new attributes append (duplicate names merge behaviours); new behaviours append (no dup); purpose filled if empty; relationships de-duplicated by string value; anchors unioned by `anchor_id`.
- `_refresh_meta()` keeps counts current after every merge.

### Phase 3 (AI20.5–6) — built 2026-12-28 19:45
Added `detect_contradictions(stack)` and `record_revision(stack, change, root=None)`:
- `detect_contradictions` — deterministic contradiction detection for conflicting definitions and behaviours (explicit negation polarity; normalised trim/casefold inequality; no LLM). Idempotent; original entry text preserved.
- `record_revision` — ordered UTC revision history with optional stack-local snapshot persistence under `<root>/_stacks/<stack_id>.json`. Consecutive identical changes are idempotent; invalid stack IDs and empty changes rejected.
- Snapshot writes via temp file + atomic replace; no temp files left behind.

## Tests
- `test_ai20_stack.py` — phase 1 (build_stack), phase 2 (merge_entry), phase 3 (18 contradiction/revision tests) all pass.
- `run_tests.py`: ALL 37 SUITES PASSED 2026-12-28 19:45 (B1–B21, AU01–AU03, MM, QM1–QM4.2, C1–C2, AI11, AI13–AI20).

## Files changed
- `book-reader\stack_engine.py` — added `merge_entry`, `_norm_path`, `_find_entry`, `_attr_names`, `_refresh_meta`; `build_stack` now calls `_aggregate_relationships`; added `detect_contradictions`, `record_revision`, and supporting helpers (`_p3_norm`, `_p3_path`, `_p3_id`, `_p3_polarity`, `_p3_conflicting_behaviours`, `_p3_attributes`, `_p3_behaviours`, `_p3_snapshot_path`, `_p3_write_snapshot`).
- `book-reader\test_ai20_stack.py` — added phase 2 merge tests + phase 3 contradiction/revision tests (inline).
- `docs\4-ai\AI20-stack-engine_plan.md` — status updated; completion gate cleared.
- `docs\4-ai\AI20-stack-engine_roadmap.md` — phase 3 ticked ✅; feature complete.
- `CBC PEDIGREE.md` — pedigree mark + history row updated.
- `CHANGELOG.md` — new entry.

## What the user can do
Call `build_stack(root, subject, concept)` to retrieve notes+anchors into a stack, then `merge_entry(stack, contribution)` to fold new contributions in without silently overwriting. Use `detect_contradictions(stack)` to see disagreements between contributions; `record_revision(stack, change)` to track history. Stacks stay read-only relative to `concept.json` on disk.

## Known limits
- Relationships on entries are plain strings (from notes), not structured `{from,type,to}` dicts.
- No harness/app wiring yet (call sites adopt the API later, e.g. AI21 reconstruct).
- No LLM-assisted contradiction judgement; v1 is deterministic string rules only.

## Approval
**Approved:** 2026-12-27 21:39 (phase plan); phases 1–3 built per plan without deviation.
