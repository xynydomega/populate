# AI22 Formalisation Engine — Completed Record (Phases 1-5)

**Status:** Phases 1-5 built 2026-12-29 08:45; unit tests pass; AI20 + AI21 tests remain green.
**Phase:** AI22.1–6 complete ✅ (all six operations implemented).
**Build plan:** `docs\4-ai\AI22-formalisation-engine_plan.md`
**Roadmap:** `docs\4-ai\AI22-formalisation-engine_roadmap.md`

## What was built

### Phase 1 (AI22.1–2) — built 2026-12-29 07:55

**`validate_structure(reconstruction)`** — AI22.1 structural validation.
- Checks required top-level fields: intent, knowledge, ordered, candidate, continuity.
- Detects empty/malformed candidate (EMPTY_CANDIDATE, CANDIDATE_NOT_A_DICT, fatal).
- Rejects source_verified=True (INVENTED_VERIFICATION, fatal) — never invent verification.
- Intent-specific: comparison requires ≥2 comparison branches (MISSING_COMPARISON_CONCEPT, fatal).
- Candidate without knowledge rejected (CANDIDATE_WITHOUT_KNOWLEDGE, fatal).
- Missing ordered-item fields detected (MISSING_ORDERED_ITEM_FIELD, fatal).
- Missing contradiction-note fields detected (MISSING_CONTRADICTION_FIELD, fatal).
- Fatal vs repairable severity levels; valid=False only on fatal issues.
- Input never mutated.

**`validate_anchors(reconstruction, evidence)`** — AI22.2 anchor validation.
- Checks referenced anchor IDs against AI19 anchor store (or evidence override).
- Flags UNSUPPORTED_SOURCE_CLAIM (repairable) for anchors not in store.
- Flags UNSUPPORTED_CERTAINTY (repairable) when source_verified=True with no anchors.
- Valid anchors preserved; ordinary conversation with no anchors is fine.
- Never promotes semantic similarity into verification.
- Input never mutated.

**`validate_phase1(reconstruction, evidence)`** — combined entry point.
- Runs structural then anchor validation.
- Returns combined report with structural, anchors, valid, and all issues.

### Phase 2 (AI22.3) — built 2026-12-29 08:10

**`validate_consistency(reconstruction, stack)`** — AI22.3 consistency validation.
- Compares candidate claims against AI20 stack knowledge blobs (definitions, purposes, behaviours, relationships, attributes).
- Known contradictions respected: if candidate asserts one side of a known contradiction without the other, CONTRADICTION_ONE_SIDED flagged (repairable).
- Certainty checked against evidence: certainty language (always, never, all, universally, etc.) with no evidence → UNSUPPORTED_CERTAINTY; with low-relevance evidence → CERTAINTY_EXCEEDS_EVIDENCE.
- MiniLM semantic relevance used as inspection signal, not proof of truth.
- Irrelevant contradictions excluded (different subject/concept).
- Input never mutated.

**`decide_validation(validation_report)`** — AI22.3 decision.
- ACCEPT: no fatal issues, no repairable issues.
- REPAIR: no fatal issues, repairable issues exist.
- REJECT: any fatal issue.
- Returns decision, reason, issues, fatal_count, repairable_count.

**`validate_phase2(reconstruction, stack, evidence)`** — combined entry point.
- Runs Phase 1 (structural + anchor) + Phase 2 (consistency) validations.
- Combines all issues, then decides.
- Returns phase1, consistency, decision, valid, issues.

### Phase 3 (AI22.5) — built 2026-12-29 08:15

**`repair_candidate(reconstruction, issues, repairer=None)`** — AI22.5 repair.
- Builds repair instructions from validation issues (code-specific guidance).
- Calls repairer (Groq/mock) with original candidate, instructions, and permitted evidence.
- Repaired candidate has source_verified=False (repair cannot create verification).
- Returns repair instructions, repair error, repairer_used flag.
- Graceful degradation when no repairer available.
- Repairer failure handled safely.

**`run_bounded_retry(reconstruction, validator, repairer=None, max_retries=2)`** — AI22.5 bounded retry.
- Python owns retry counter, max_retries default 2.
- Attempt 0: initial validation. ACCEPT → done. REJECT → stop immediately. REPAIR → attempt repair within budget.
- Each repair attempt re-validates the repaired candidate.
- Retry exhaustion → EXHAUSTED decision, explicit non-success result.
- Generator/repairer failure handled safely.
- Failed candidates do not modify memory (memory_safe=True).
- Never enters an uncontrolled generation loop.

### Phase 4 (AI22.4) — built 2026-12-29 08:26

**`commit_memory(validation_result, memory_adapter, stack=None, contribution=None)`** — AI22.4 safe memory commit.
- Commits only when validation decision == ACCEPT.
- Requires eligible contribution (concept path + content).
- Requires provenance (anchors to source fragments).
- Never silently overwrites existing knowledge (adapter owns merge logic).
- Persistence failure reported, not swallowed.
- memory_safe=True always — existing memory never corrupted.
- No commit on REPAIR/REJECT/EXHAUSTED decisions.
- No commit when no stack, no adapter, no contribution, or no provenance.

### Phase 5 (AI22.6) — built 2026-12-29 08:45

**`deliver_response(validation_result, repaired_candidate=None)`** — AI22.6 final delivery.
- Accepted: returns response text with full validation metadata (structural, anchors, consistency), attempts, memory_commit, empty issues.
- Rejected/exhausted: returns response=null, issues listed, memory_commit with committed=False.
- Invalid validation result → rejected with INVALID_VALIDATION_RESULT issue.
- Missing decision → rejected with MISSING_DECISION issue.
- Never delivers on non-ACCEPT decisions.

**`formalise(reconstruction, stack, context, generator, repairer, memory_adapter, contribution, max_retries)`** — AI22.6 orchestrator.
- Complete pipeline: structural → anchor → consistency → decision → (repair → retry → revalidate) → commit → deliver.
- Accept path: validate → commit → deliver response.
- Repair path: validate → REPAIR → bounded retry → revalidate → ACCEPT → commit → deliver.
- Reject path: validate → REJECT → no commit → deliver rejected (response=null).
- Exhausted path: retry exhausted → EXHAUSTED → no commit → deliver rejected.
- Invalid reconstruction → rejected immediately.
- Pipeline trace recorded for each phase.
- memory_safe=True always — no memory mutation on non-accept.

## Tests

- `test_ai22_formalise.py` — 70 tests, all pass (22 Phase 1 + 12 Phase 2 + 12 Phase 3 + 12 Phase 4 + 12 Phase 5):
  - Valid reconstruction accepted (input not mutated).
  - Minimal valid reconstruction accepted.
  - Empty candidate detected (fatal).
  - None candidate detected (fatal).
  - Missing top-level field detected (fatal).
  - Non-dict input rejected (NOT_A_DICT, fatal).
  - source_verified=True flagged (INVENTED_VERIFICATION, fatal).
  - Candidate without knowledge flagged (fatal).
  - Comparison missing second concept detected (fatal).
  - Comparison with two concepts valid.
  - Ordered item missing field detected (fatal).
  - Contradiction note missing field detected (fatal).
  - Severity levels: fatal vs repairable.
  - Valid anchor preserved (anchors_checked=1, anchors_valid=1).
  - Invalid anchor flagged (UNSUPPORTED_SOURCE_CLAIM, repairable).
  - Unsupported certainty flagged (UNSUPPORTED_CERTAINTY, repairable).
  - Ordinary conversation with no anchors is fine.
  - Non-dict input to anchor validation rejected.
  - Anchor validation does not mutate input.
  - Combined validate_phase1: valid case and invalid case.
  - Consistency: compatible knowledge accepted.
  - Consistency: not-a-dict rejected.
  - Consistency: not-a-stack rejected.
  - Consistency: does not mutate input.
  - Consistency: contradiction one-sided flagged (CONTRADICTION_ONE_SIDED).
  - Consistency: unsupported certainty flagged.
  - Consistency: certainty exceeds evidence flagged.
  - Consistency: irrelevant contradiction excluded.
  - Decision: ACCEPT when no issues.
  - Decision: REPAIR when repairable issues.
  - Decision: REJECT when fatal issues.
  - Decision: REJECT when mixed fatal + repairable.
  - Decision: invalid report rejected.
  - validate_phase2: ACCEPT, REPAIR, REJECT paths.
  - Repair: no issues → no repair attempted.
  - Repair: empty candidate → no repair.
  - Repair: not-a-dict → error.
  - Repair: builds correct instructions from issues.
  - Repair: no repairer → no repair attempted.
  - Repair: repairer failing → error handled.
  - Repair: repairer empty → error handled.
  - Repair: preserves source_verified=False.
  - Bounded retry: accept on first attempt.
  - Bounded retry: repair then accept.
  - Bounded retry: exhausted after max_retries.
  - Bounded retry: fatal reject without repair.
  - Bounded retry: repairer unavailable → exhausted.
  - Bounded retry: validator failure → REJECT safely.
  - Bounded retry: memory_safe=True.
  - Bounded retry: zero retries → exhausted.
  - Commit: accepts valid eligible contribution.
  - Commit: no contribution → no-op.
  - Commit: rejected candidate not committed.
  - Commit: no stack → no commit.
  - Commit: ineligible contribution → no commit.
  - Commit: missing provenance → no commit.
  - Commit: no memory adapter → no commit.
  - Commit: persistence failure reported, memory preserved.
  - Commit: adapter declined → no commit.
  - Commit: REPAIR decision not committed.
  - Commit: EXHAUSTED decision not committed.
  - Commit: invalid validation result → no commit.
  - Commit: preserves existing stack on failure.
  - Delivery: accepted response with validation metadata.
  - Delivery: rejected response with response=null.
  - Delivery: exhausted response with response=null.
  - Delivery: invalid validation_result rejected.
  - Delivery: missing decision rejected.
  - formalise: accept end-to-end.
  - formalise: reject end-to-end.
  - formalise: repair then accept end-to-end.
  - formalise: exhausted end-to-end.
  - formalise: invalid reconstruction rejected.
  - formalise: no memory commit when not accepted.
  - formalise: pipeline trace recorded.

## Files changed

- `book-reader\formalisation_engine.py` — new: `validate_structure`, `validate_anchors`, `validate_phase1`, `validate_consistency`, `decide_validation`, `validate_phase2`, `repair_candidate`, `run_bounded_retry`, `commit_memory`, `deliver_response`, `formalise`, MiniLM helpers, decision constants (ACCEPT/REPAIR/REJECT).
- `book-reader\test_ai22_formalise.py` — new: 70 Phase 1-5 tests.
- `book-reader\run_tests.py` — added `test_ai22_formalise.py` to SUITES.
- `docs\4-ai\AI22-formalisation-engine_plan.md` — Phases 1-5 marked built.
- `docs\4-ai\AI22-formalisation-engine_roadmap.md` — Phases 1-5 ticked ✅.
- `CBC PEDIGREE.md` — pedigree mark + history row updated.
- `CHANGELOG.md` — new entry.

## What the user can do

Call `formalise(reconstruction, stack, context, generator, repairer, memory_adapter, contribution, max_retries)` to run the complete AI22 pipeline: all six operations (AI22.1–6) from structural validation through final delivery. Returns status (accepted/rejected), response text or null, validation metadata, memory commit result, issues, and pipeline trace. Call `deliver_response(validation_result, repaired_candidate)` for standalone delivery. Call `commit_memory(...)` for standalone safe memory commit.

## Known limits

- AI21 Reconstruction Engine is a prerequisite (complete).
- AI20 Stack Engine is a prerequisite (complete).
- AI19 Anchor Engine is a prerequisite (complete).
- No live Groq calls in tests (mock generator/repairer/adapter used).
- MiniLM is semantic assistance only, not a truth detector.
- AI22 feature is complete; no further AI22 phases planned.

## Approval

**Approved:** 2026-12-29 07:53 (user: "Approved").
**Phase 1 built:** 2026-12-29 07:55.
**Phase 2 built:** 2026-12-29 08:10.
**Phase 3 built:** 2026-12-29 08:15.
**Phase 4 built:** 2026-12-29 08:26.
**Phase 5 built:** 2026-12-29 08:45.
**AI22 feature complete.**
