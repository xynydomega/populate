# AI21 Reconstruction Engine — Completed Record (Phases 1-3)

**Status:** Phases 1-3 built 2026-12-29 07:00; unit tests pass; AI20 tests remain green.
**Phase:** AI21.1–5 complete ✅ (all five operations implemented).
**Build plan:** `docs\4-ai\AI21-reconstruction-engine_plan.md`
**Roadmap:** `docs\4-ai\AI21-reconstruction-engine_roadmap.md`

## What was built

### Phase 1 (AI21.1–2) — built 2026-12-29 06:45

**`identify_intent(question, context=None)`** — AI21.1 question intent classification.
- Python structural rules: keyword-based pattern matching (definition, enumeration, comparison, explanation, ordinary_conversation).
- MiniLM semantic matching: semantic similarity against intent examples for paraphrase recognition (reuses `book-reader/semantic_helper.py`).
- Python has final say: if Python and MiniLM disagree, Python's structural result wins; agreement boosts confidence.
- Graceful degradation when MiniLM unavailable (Python rules alone).
- Context extraction: subject, concept, pronoun references from context dict.

**`select_knowledge(stack, intent)`** — AI21.2 knowledge selection.
- Python structural filtering: exact subject/concept path match takes priority.
- MiniLM semantic relevance ranking of stack components.
- Anchor preservation from selected entries.
- Empty-stack handling: returns empty result gracefully.
- Contradiction awareness: surfaces contradictions relevant to selected entries.
- Exact concept paths override misleading similarity.
- Does not modify the source stack.

### Phase 2 (AI21.3–4) — built 2026-12-29 06:55

**`order_response(selected_knowledge, intent)`** — AI21.3 response ordering.
- Python hard ordering rules adapted to intent:
  - Definition: definition → purpose → attributes → behaviours → relationships
  - Comparison: comparison branches + comparison links
  - Explanation: purpose → definition → behaviours → attributes
  - Enumeration: enumeration items + purposes
  - Ordinary conversation: statements without forced academic structure
- MiniLM relatedness signals: grouping hints for closely related items (similarity > 0.75).
- Contradiction notes surfaced after ordered content.

**`generate_candidate(ordered_knowledge, generator)`** — AI21.4 candidate generation.
- Python builds knowledge-constrained prompt from ordered items.
- Groq (or injected mock generator) produces candidate text.
- Generator injection for offline tests.
- Generator failure handled gracefully (returns error, no crash).
- No invented source-verification status (always `False`).
- Optional MiniLM semantic coverage signal (similarity ≠ truth).

### Phase 3 (AI21.5) — built 2026-12-29 07:00

**`resolve_continuity(candidate, context)`** — AI21.5 conversation continuity.
- Python reference/state tracking + MiniLM previous-turn matching.
- Pronoun follow-up resolution: "its", "they", "them", "these", "those", "it", "this", "that" resolved against previous turns.
- Subject continuity: previous turn matching current subject/concept is marked relevant.
- Unrelated previous-turn exclusion: turns with different subject/concept are excluded from response context.
- MiniLM ranks previous turns by semantic relevance to current question.
- Graceful degradation when MiniLM unavailable (structural resolution only).

**`reconstruct(question, stack, context=None, generator=None)`** — full orchestrator (Phases 1-3).
- Runs identify_intent → select_knowledge → order_response → generate_candidate → resolve_continuity.
- All five AI21 operations work together.

## Tests

- `test_ai21_reconstruct.py` — 34 tests, all pass:
  - Intent classification: definition, enumeration, comparison, explanation, ordinary_conversation, empty question.
  - Context extraction: subject, concept, reference from context dict.
  - MiniLM paraphrase recognition (mocked embed).
  - MiniLM unavailable: graceful degradation.
  - Knowledge selection: exact subject+concept, subject only, empty stack.
  - Anchor preservation.
  - Contradiction awareness: surfaces relevant, excludes irrelevant.
  - Exact concept path wins over similarity.
  - Component extraction: definitions, purposes, behaviours, attributes, relationships.
  - Ordering: definition, comparison, explanation, ordinary conversation orders.
  - Contradictions surfaced in ordering.
  - Candidate generation: mock generator, no generator, failure handling, no invented verification.
  - Orchestrator pipeline: end-to-end reconstruction with candidate.
  - Continuity: no previous turns, pronoun follow-up preserves subject, excludes unrelated turns, MiniLM unavailable graceful degradation, full pipeline with continuity.

## Files changed

- `book-reader\reconstruction_engine.py` — new: `identify_intent`, `select_knowledge`, `order_response`, `generate_candidate`, `resolve_continuity`, `reconstruct`, MiniLM helper functions.
- `book-reader\test_ai21_reconstruct.py` — new: 34 Phase 1-3 tests.
- `book-reader\run_tests.py` — added `test_ai21_reconstruct.py` to SUITES.
- `docs\4-ai\AI21-reconstruction-engine_plan.md` — Phases 1-3 marked built.
- `docs\4-ai\AI21-reconstruction-engine_roadmap.md` — Phases 1-3 ticked ✅.
- `CBC PEDIGREE.md` — pedigree mark + history row updated.
- `CHANGELOG.md` — new entry.

## What the user can do

Call `reconstruct(question, stack, context, generator)` to run the full AI21 pipeline (all five operations): intent classification, knowledge selection, ordering, candidate generation, and conversation continuity. Returns intent, knowledge components, ordered items, candidate dict (with text, prompt, coverage signal), and continuity metadata (resolved references, relevant/excluded previous turns).

## Known limits

- AI20 Stack Engine is a prerequisite (complete).
- No harness/app wiring yet (call sites adopt the API later, e.g. AI22).
- No live Groq calls in tests (mock generator used).
- MiniLM is semantic assistance only, not a reasoning engine.
- Similarity signals cannot prove a claim is true or verified.
- AI22 formalisation (accept/repair/reject) not yet built.

## Approval

**Approved:** 2026-12-29 06:25 (user: "Approved").
**Phase 1 built:** 2026-12-29 06:45.
**Phase 2 built:** 2026-12-29 06:55.
**Phase 3 built:** 2026-12-29 07:00.
**AI21 feature complete.**
