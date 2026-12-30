# AI22 Formalisation Engine — Build Plan

## Status
- **2026-12-29 07:49:** proposed from AI12, page 1292 (§ AI22 six operations).
- **Approved:** 2026-12-29 07:53 (user: "Approved").
- **Phase 1:** built 2026-12-29 07:55 — AI22.1 structural validation + AI22.2 anchor validation.
- **Phase 2:** built 2026-12-29 08:10 — AI22.3 consistency validation + decision (ACCEPT/REPAIR/REJECT).
- **Phase 3:** built 2026-12-29 08:15 — AI22.5 repair + bounded retry (max 2).
- **Phase 4:** built 2026-12-29 08:26 — AI22.4 safe memory commit.
- **Phase 5:** built 2026-12-29 08:45 — AI22.6 final delivery + orchestrator `formalise()` — AI22 feature complete.
- **Dependency:** AI21 Reconstruction Engine — complete (phases 1-3 built 2026-12-29 07:00).
- **Reuse:** `book-reader/semantic_helper.py`, `book-reader/reconstruction_engine.py`, AI19 anchor structures, AI20 stack structures, existing Groq generator interface.
- **Next:** AI22 formalisation engine (this feature).

## Goal

AI22 is where POPULATE stops trusting a response simply because the AI generated it.

AI21 constructs a candidate response. AI22 controls: inspect → validate → repair/reject → commit → deliver.

AI21 determines what the response should say. AI22 determines whether the system is permitted to say it and whether any associated knowledge is permitted to persist.

## The six AI22 operations (from AI12)

| ID | Operation | Responsibility |
|----|-----------|----------------|
| AI22.1 | Structural validation | Is the output structurally acceptable? |
| AI22.2 | Anchor validation | Is source-dependent knowledge supported by valid anchors? |
| AI22.3 | Consistency validation | Does the candidate respect existing knowledge and uncertainty? |
| AI22.4 | Memory commit | Can approved changes safely enter memory? |
| AI22.5 | Bounded retry | Can a failed candidate be repaired within a limit? |
| AI22.6 | Final response delivery | Can the validated response be released? |

Original test requirements:
- Invalid candidate rejected.
- Missing required fields repaired.
- Unsupported certainty flagged.
- Failed extraction does not corrupt existing notes.
- Maximum retry count enforced.

## Division of intelligence (retains AI21 architecture)

| Component | Role in AI22 |
|-----------|-------------|
| **Python** | Final authority, rules, validation, decisions, retry limits, safe persistence. |
| **MiniLM** | Semantic comparison, relevance signals (NOT proof of truth). Reuses `semantic_helper.py`. |
| **Groq** | Complex interpretation, candidate repair, linguistic correction (NOT proof of correctness). |
| **AI20** | Existing structured knowledge and contradictions. |
| **AI19** | Anchor evidence. |
| **AI21** | Candidate reconstruction. |

Boundaries:
- MiniLM similarity ≠ proof of truth.
- Groq confidence ≠ proof of correctness.
- A fluent answer ≠ necessarily acceptable.
- Python determines whether validation conditions are satisfied.

## Build Plan (one phase at a time)

| Phase | Operations | Files |
|-------|-----------|-------|
| **1 · AI22.1–2 structural + anchor validation** | `validate_structure(reconstruction)` — required fields, empty/malformed candidate, intent-specific requirements, omitted concepts, metadata compatibility. `validate_anchors(reconstruction, evidence)` — source-dependent claims, supporting anchors, exact anchor identity, anchored vs generated info, unsupported certainty flagged. | `formalisation_engine.py` (new), `test_ai22_formalise.py` (new), `run_tests.py` |
| **2 · AI22.3 consistency validation + decision** | `validate_consistency(reconstruction, stack)` — compare claims vs AI20 knowledge, respect contradictions, check certainty vs evidence, preserve uncertainty. `decide_validation(validation_report)` — ACCEPT / REPAIR / REJECT. | `formalisation_engine.py`, `test_ai22_formalise.py` |
| **3 · AI22.5 repair + bounded retry** | `repair_candidate(reconstruction, issues, repairer=None)` — Groq/mock receives exact issues + permitted evidence. `run_bounded_retry(reconstruction, validator, repairer=None, max_retries=2)` — Python owns retry counter, generator failure handled safely, retry exhaustion = explicit non-success. | `formalisation_engine.py`, `test_ai22_formalise.py` |
| **4 · AI22.4 safe memory commit** | `commit_memory(validation_result, memory_adapter)` — commit only on validation success + eligible contribution + provenance available; no silent overwrite; preserve existing knowledge on failure; no commit on rejected/exhausted candidates. | `formalisation_engine.py`, `test_ai22_formalise.py` |
| **5 · AI22.6 final delivery + orchestrator** | `deliver_response(validation_result)` — accepted/rejected output contract. `formalise(reconstruction, stack, context=None, generator=None)` — full pipeline: structural → anchor → consistency → decision → (repair → retry → revalidate) → commit → deliver. | `formalisation_engine.py`, `test_ai22_formalise.py`, `run_tests.py` |

Tests: `test_ai22_formalise.py` added to `book-reader\run_tests.py`.  
If a phase needs a file outside this list → **stop and ask**.

## Test (unit, expected)

| Phase | Expected |
|-------|----------|
| 1 | Valid reconstruction accepted; empty candidate detected; missing required fields detected; comparison missing second concept detected; invalid anchor rejected; existing valid anchor preserved; unsupported source claim flagged; MiniLM similarity cannot establish verification; ordinary conversation doesn't require artificial anchors; validators don't mutate AI21 output |
| 2 | Compatible knowledge accepted; known contradiction surfaced; unsupported certainty flagged; conditional knowledge not universalised; similarity doesn't override exact evidence; irrelevant contradiction excluded; ambiguous evidence qualified; fatal issue → rejection; recoverable issue → repair; valid → acceptance |
| 3 | First candidate accepted without retry; missing field repaired; unsupported certainty corrected; repairer introduces new defect → revalidated; generator failure handled; max retries enforced; no infinite loop; exhaustion returns failure; rejected attempts don't mutate knowledge |
| 4 | Valid eligible contribution committed; valid response without new knowledge → no-op; invalid candidate doesn't commit; failed extraction doesn't corrupt notes; duplicate commit prevented; anchors preserved; revision metadata preserved; persistence failure reported; rejected candidate leaves memory unchanged |
| 5 | Valid candidate delivered; repaired candidate delivered; rejected candidate not delivered as accepted; retry exhaustion handled; validation metadata returned; commit result returned; AI21→AI22 end-to-end works; AI20 + AI21 regression green; full runner green |

Also: full `python run_tests.py` must stay green (37+ existing suites + AI21 + AI22).

## Manual Testing

- Valid candidate: delivered as accepted with validation metadata.
- Defective candidate (unsupported certainty): repaired within retry limit, then delivered or rejected.
- Rejected candidate: not delivered, memory unchanged.
- Retry exhaustion: explicit failure returned, no infinite loop.

## User Capibilities

Submit an AI21 reconstruction to AI22 and receive a controlled output: accepted response with validation metadata, or rejected response with issues and blocked memory commit — nothing unsafe enters memory.

## Depends on
- AI21 Reconstruction Engine (complete).
- AI20 Stack Engine (complete).
- AI19 Anchor Engine (complete).
- `book-reader/semantic_helper.py` (MiniLM, existing).
- Not on any later feature.

## Later (not this plan)
- Reader UI integration.
- Live Groq calls (tests use mock generators/repairers).
- New memory architecture (reuse AI20/AI19 persistence).

## Out of scope
- Rewrite AI17–AI21.
- Replace AI21's reconstruction responsibilities.
- MiniLM as truth detector.
- Unlimited retries.
- New memory architecture.
- Reader UI integration.
- Completion claims before actual tests.

## Approval
**Pending.** Say "approved" to begin AI22 phases 1–5.

<!-- POPULATE-DOC-SYNC-AI22 -->

## Current Implementation Position

**Documentation synchronized:** 2026-12-29 08:45

### Verified baseline

- AI22 Phase 1 (AI22.1–2): built 2026-12-29 07:55.
- AI22 Phase 2 (AI22.3): built 2026-12-29 08:10.
- AI22 Phase 3 (AI22.5): built 2026-12-29 08:15.
- AI22 Phase 4 (AI22.4): built 2026-12-29 08:26.
- AI22 Phase 5 (AI22.6): built 2026-12-29 08:45 — AI22 feature complete.
- `validate_structure(reconstruction)` — AI22.1 structural validation. Checks required top-level fields, empty/malformed candidate, intent-specific requirements (comparison needs ≥2 branches), candidate/metadata compatibility, source_verified never True, missing ordered-item/contradiction fields. Fatal vs repairable severity levels.
- `validate_anchors(reconstruction, evidence)` — AI22.2 anchor validation. Checks referenced anchor IDs against AI19 anchor store, flags UNSUPPORTED_SOURCE_CLAIM, flags UNSUPPORTED_CERTAINTY when source_verified=True with no anchors. Never promotes semantic similarity into verification.
- `validate_phase1(reconstruction, evidence)` — combined entry point running both validations.
- `validate_consistency(reconstruction, stack)` — AI22.3 consistency validation. Compares candidate claims against AI20 stack knowledge, respects known contradictions (CONTRADICTION_ONE_SIDED), checks certainty vs evidence (UNSUPPORTED_CERTAINTY, CERTAINTY_EXCEEDS_EVIDENCE), preserves uncertainty, MiniLM semantic relevance signals (not proof of truth).
- `decide_validation(validation_report)` — AI22.3 decision. Returns ACCEPT (no issues), REPAIR (repairable issues only), or REJECT (any fatal issue).
- `validate_phase2(reconstruction, stack, evidence)` — combined entry point running Phase 1 + Phase 2 validations, then decides.
- `repair_candidate(reconstruction, issues, repairer=None)` — AI22.5 repair. Builds repair instructions from validation issues, calls repairer (Groq/mock) with permitted evidence, returns repaired candidate with source_verified=False.
- `run_bounded_retry(reconstruction, validator, repairer=None, max_retries=2)` — AI22.5 bounded retry. Python owns retry counter, attempts initial validation + up to max_retries repairs, returns EXHAUSTED on budget exhaustion, never mutates memory.
- `commit_memory(validation_result, memory_adapter, stack=None, contribution=None)` — AI22.4 safe memory commit. Commits only on ACCEPT decision with eligible contribution + provenance. Never commits on rejected/exhausted/repair decisions. Never silently overwrites. Reports persistence failure. memory_safe=True always.
- `deliver_response(validation_result, repaired_candidate=None)` — AI22.6 final delivery. Returns accepted response with full validation metadata, or rejected response with response=null and issues. Never delivers on non-ACCEPT decisions.
- `formalise(reconstruction, stack, context, generator, repairer, memory_adapter, contribution, max_retries)` — AI22.6 orchestrator. Complete pipeline: structural → anchor → consistency → decision → (repair → retry → revalidate) → commit → deliver. Returns final status, response, validation metadata, memory commit, issues, and pipeline trace.
- Tests: `test_ai22_formalise.py` — 70 tests all pass (22 Phase 1 + 12 Phase 2 + 12 Phase 3 + 12 Phase 4 + 12 Phase 5).
- AI20 + AI21 tests remain green. Full run_tests.py green.

### Completed implementation — Phase 1 (historical)

1. Structural validation built (`validate_structure`).
   - Required top-level fields checked (intent, knowledge, ordered, candidate, continuity).
   - Empty/malformed candidate detected (EMPTY_CANDIDATE, CANDIDATE_NOT_A_DICT).
   - source_verified=True rejected (INVENTED_VERIFICATION, fatal).
   - Comparison intent requires ≥2 comparison branches (MISSING_COMPARISON_CONCEPT, fatal).
   - Candidate without knowledge rejected (CANDIDATE_WITHOUT_KNOWLEDGE, fatal).
   - Missing ordered-item fields detected (MISSING_ORDERED_ITEM_FIELD, fatal).
   - Missing contradiction fields detected (MISSING_CONTRADICTION_FIELD, fatal).
   - Input never mutated.
2. Anchor validation built (`validate_anchors`).
   - Referenced anchor IDs checked against AI19 anchor store.
   - UNSUPPORTED_SOURCE_CLAIM flagged for missing anchors.
   - UNSUPPORTED_CERTAINTY flagged when source_verified=True with no anchors.
   - Valid anchors preserved; ordinary conversation with no anchors is fine.
   - Input never mutated.
3. Combined Phase 1 entry point built (`validate_phase1`).
4. test_ai22_formalise.py created with 22 tests.
5. Full test suite run — AI20 + AI21 + AI22 green.
6. Completion records updated after verification.

### Completed implementation — Phase 2 (historical)

1. Consistency validation built (`validate_consistency`).
   - Compares candidate claims against AI20 stack knowledge blobs (definitions, purposes, behaviours, relationships, attributes).
   - Known contradictions respected: if candidate asserts one side of a known contradiction without the other, CONTRADICTION_ONE_SIDED flagged (repairable).
   - Certainty checked against evidence: certainty language (always, never, all, universally, etc.) with no evidence → UNSUPPORTED_CERTAINTY; with low-relevance evidence → CERTAINTY_EXCEEDS_EVIDENCE.
   - MiniLM semantic relevance used as inspection signal, not proof of truth.
   - Irrelevant contradictions excluded (different subject/concept).
   - Input never mutated.
2. Decision built (`decide_validation`).
   - ACCEPT: no fatal issues, no repairable issues.
   - REPAIR: no fatal issues, repairable issues exist.
   - REJECT: any fatal issue.
3. Combined Phase 2 entry point built (`validate_phase2`).
   - Runs Phase 1 (structural + anchor) + Phase 2 (consistency) validations.
   - Combines all issues, then decides.
4. test_ai22_formalise.py extended with 12 Phase 2 tests (34 total).
5. Full test suite run — AI20 + AI21 + AI22 green.
6. Completion records updated after verification.

### Completed implementation — Phase 3 (historical)

1. Repair built (`repair_candidate`).
   - Builds repair instructions from validation issues (code-specific guidance).
   - Calls repairer (Groq/mock) with original candidate, instructions, and permitted evidence.
   - Repaired candidate has source_verified=False (repair cannot create verification).
   - Returns repair instructions, repair error, repairer_used flag.
   - Graceful degradation when no repairer available.
2. Bounded retry built (`run_bounded_retry`).
   - Python owns retry counter, max_retries default 2.
   - Attempt 0: initial validation. ACCEPT → done. REJECT → stop immediately. REPAIR → attempt repair within budget.
   - Each repair attempt re-validates the repaired candidate.
   - Retry exhaustion → EXHAUSTED decision, explicit non-success result.
   - Generator/repairer failure handled safely.
   - Failed candidates do not modify memory (memory_safe=True).
   - Never enters an uncontrolled generation loop.
3. test_ai22_formalise.py extended with 12 Phase 3 tests (46 total).
4. Full test suite run — AI20 + AI21 + AI22 green.
5. Completion records updated after verification.

### Completed implementation — Phase 4 (historical)

1. Safe memory commit built (`commit_memory`).
   - Commits only when validation decision == ACCEPT.
   - Requires eligible contribution (concept path + content).
   - Requires provenance (anchors to source fragments).
   - Never silently overwrites existing knowledge (adapter owns merge logic).
   - Persistence failure reported, not swallowed.
   - memory_safe=True always — existing memory never corrupted.
   - No commit on REPAIR/REJECT/EXHAUSTED decisions.
   - No commit when no stack, no adapter, no contribution, or no provenance.
2. test_ai22_formalise.py extended with 12 Phase 4 tests (58 total).
3. Full test suite run — AI20 + AI21 + AI22 green.
4. Completion records updated after verification.

### Completed implementation — Phase 5 (historical)

1. Final delivery built (`deliver_response`).
   - Accepted: returns response text with full validation metadata (structural, anchors, consistency), attempts, memory_commit, empty issues.
   - Rejected/exhausted: returns response=null, issues listed, memory_commit with committed=False.
   - Invalid validation result → rejected with INVALID_VALIDATION_RESULT issue.
   - Missing decision → rejected with MISSING_DECISION issue.
   - Never delivers on non-ACCEPT decisions.
2. Orchestrator built (`formalise`).
   - Complete pipeline: structural → anchor → consistency → decision → (repair → retry → revalidate) → commit → deliver.
   - Accept path: validate → commit → deliver response.
   - Repair path: validate → REPAIR → bounded retry → revalidate → ACCEPT → commit → deliver.
   - Reject path: validate → REJECT → no commit → deliver rejected (response=null).
   - Exhausted path: retry exhausted → EXHAUSTED → no commit → deliver rejected.
   - Invalid reconstruction → rejected immediately.
   - Pipeline trace recorded for each phase.
   - memory_safe=True always — no memory mutation on non-accept.
3. test_ai22_formalise.py extended with 12 Phase 5 tests (70 total).
4. Full test suite run — AI20 + AI21 + AI22 green.
5. Completion records updated after verification.

### Implementation files

- book-reader/formalisation_engine.py (new)
- book-reader/test_ai22_formalise.py (new)

### Documentation after verification

- docs/4-ai/AI22-formalisation-engine_plan.md
- docs/4-ai/AI22-formalisation-engine_roadmap.md
- docs/4-ai/AI22-formalisation-engine_done.md
- CBC PEDIGREE.md
- CHANGELOG.md

### Required verification (all phases)

- Valid reconstruction accepted.
- Empty candidate detected.
- Missing required fields detected.
- Invalid anchor rejected (flagged as issue).
- Existing valid anchor preserved.
- Unsupported source claim flagged.
- Unsupported certainty flagged.
- MiniLM similarity cannot establish source verification.
- Validators do not mutate AI21 output.
- Known contradictions surfaced (CONTRADICTION_ONE_SIDED).
- Certainty exceeds evidence flagged.
- Irrelevant contradictions excluded.
- ACCEPT when no issues, REPAIR when repairable, REJECT when fatal.
- Repair builds correct instructions from issues.
- Repair preserves source_verified=False.
- Repairer failure handled gracefully.
- Bounded retry accepts on first attempt.
- Bounded retry repairs then accepts.
- Bounded retry exhausts after max_retries.
- Bounded retry rejects fatal issues without repair.
- Bounded retry handles validator failure safely.
- Bounded retry memory_safe=True.
- Commit only on ACCEPT decision.
- Commit requires eligible contribution + provenance.
- Commit never silently overwrites existing knowledge.
- Persistence failure reported, memory preserved.
- No commit on REPAIR/REJECT/EXHAUSTED.
- Deliver accepted response with full metadata.
- Deliver rejected response with response=null.
- Deliver exhausted response with response=null.
- formalise end-to-end accept, reject, repair-then-accept, exhausted.
- formalise invalid reconstruction → rejected.
- formalise pipeline trace recorded.
- AI20 + AI21 tests remain green.
- Full run_tests.py remains green.

### Completion gate

AI22 feature complete — all six operations (AI22.1–6) implemented and tested across 5 phases.

Source baseline: Populate_Source.pdf, AI12 page 1292 (§ AI22 six operations).
