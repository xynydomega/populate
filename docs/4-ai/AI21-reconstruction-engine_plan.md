# AI21 Reconstruction Engine — Build Plan

## Status
- **2026-12-29 05:58:** proposed from `AI12-memory-structure_plan.md` § AI21 + pages 1254–1256, 1267–1268.
- **2026-12-29 06:22:** revised to include MiniLM semantic assistance layer (existing `book-reader/semantic_helper.py`).
- **Approved:** 2026-12-29 06:25 (user: "Approved").
- **Phase 1:** built 2026-12-29 06:45 — `identify_intent` + `select_knowledge` with MiniLM semantic assistance via `book-reader/semantic_helper.py`.
- **Phase 2:** built 2026-12-29 06:55 — `order_response` (AI21.3) + `generate_candidate` (AI21.4) with Groq candidate generation, mock generator injection, generator failure handling, MiniLM relatedness signals.
- **Phase 3:** built 2026-12-29 07:00 — `resolve_continuity` (AI21.5) + complete `reconstruct()` orchestrator with pronoun follow-up, subject continuity, unrelated-turn exclusion.
- **Dependency:** AI20 Stack Engine — complete (phase 3 built 2026-12-28 19:45, full suite 37/37 PASSED).
- **Next:** AI22 Formalisation Engine.

## Goal

Convert the accumulated working knowledge stack (produced by AI20) into a **coherent, relevant conversational response**, rather than allowing the model to answer independently of memory.

The model generates language. The harness determines which knowledge it should use and what it must account for.

## Pipeline

AI20 supplies structured knowledge → AI21 reconstructs it → AI22 accepts, repairs or rejects the result.

## Division of responsibilities

| Component | Role |
|-----------|------|
| **Python** | Structure — rules, state, paths, constraints, validation, execution, acceptance control. |
| **MiniLM** | Semantic recognition — similarity, relevance matching, ranking. Reuses `book-reader/semantic_helper.py`. |
| **Groq** | Interpretation and language — complex interpretation, candidate response generation. |

MiniLM is **not** the reasoning engine. It is a semantic assistance engine. Python decides what is structurally permissible; MiniLM helps identify what is semantically relevant; Groq helps interpret and express the selected knowledge; Python controls execution and acceptance.

## The five operations (AI21.1–AI21.5)

From AI12:

| Op | Name | Python | MiniLM | Groq |
|----|------|--------|--------|------|
| AI21.1 | Question intent | Structural rules, selects/evaluates intent | Semantic matching against intent patterns | Complex interpretation if needed |
| AI21.2 | Knowledge selection | Filtering, constraints, structural validity | Semantic relevance ranking of stack components | Optional |
| AI21.3 | Response ordering | Dependency and logical ordering | Relatedness signals for grouping | Optional |
| AI21.4 | Candidate generation | Supply structured evidence, ordering constraints | Optional semantic coverage signal | Generate candidate |
| AI21.5 | Conversation continuity | Track references and state, resolve validity | Match related previous turns | Linguistic reconstruction |

## How MiniLM assists each stage

### AI21.1 — Question intent

Compare the incoming question with known intent patterns using MiniLM semantic similarity scores; Python selects or evaluates the intent. Helps recognize different linguistic expressions of the same request. Python still uses explicit structural evidence where available.

### AI21.2 — Knowledge selection (MiniLM's strongest role)

Python retrieves eligible structures from the AI20 stack. MiniLM compares the question against their definitions, behaviours, and relationships, then ranks semantically relevant components. Python applies structural constraints. MiniLM ranks eligible knowledge; it never invents knowledge or bypasses exact concept paths.

### AI21.3 — Response ordering

Python establishes required concepts, respects dependencies, places prerequisites before dependent explanations. MiniLM measures semantic relatedness and suggests grouping of related evidence. Groq expresses the ordered material naturally. Semantic similarity alone cannot determine logical order.

### AI21.4 — Candidate generation

Primarily Groq's responsibility. Python supplies selected concepts, properties, behaviours, relationships, anchors, ordering constraints, uncertainty information. MiniLM may optionally provide a semantic coverage signal comparing candidate sentences against selected evidence, but similarity cannot prove a claim is supported or true.

### AI21.5 — Conversation continuity

MiniLM matches current questions with relevant prior concepts and turns. Python resolves candidate references against conversation state and structure. Groq constructs the coherent response.

## Build Plan (one phase at a time)

| Phase | Steps | Files |
|-------|-------|-------|
| **1 · AI21.1–2 intent + selection** | `identify_intent(question, context=None)` — Python structural rules + MiniLM semantic matching. `select_knowledge(stack, intent)` — Python filtering/constraints + MiniLM semantic relevance ranking; anchor preservation; empty-stack handling; contradiction awareness. Tests: definition selection, aspect selection, behaviour selection, comparison selection, irrelevant knowledge exclusion, empty stack handling, paraphrased-question retrieval, different-wording intent preservation, semantic irrelevance ranking lower, exact concept path overrides misleading similarity. | `reconstruction_engine.py` (new), `test_ai21_reconstruct.py` (new), `run_tests.py` |
| **2 · AI21.3–4 ordering + generation** | `order_response(selected_knowledge, intent)` — Python dependency/logical ordering + MiniLM relatedness signals for grouping. `generate_candidate(ordered_knowledge, generator)` — Python supplies structured evidence; Groq generates candidate; generator injection for offline tests; generator failure handling; no invented source-verification status; optional MiniLM semantic coverage signal. Tests: definition order, comparison order, multi-concept order, candidate generation with mock generator, generator failure handling, no unsupported source claims. | `reconstruction_engine.py`, `test_ai21_reconstruct.py` |
| **3 · AI21.5 + orchestrator** | `resolve_continuity(candidate, context)` — Python reference/state tracking + MiniLM previous-turn matching. `reconstruct(question, stack, context=None, generator=None)` — orchestrates all five operations. Full test-runner registration. Documentation completion records. Graceful degradation when MiniLM unavailable (if fallback is part of approved design). Tests: pronoun follow-up, subject continuity, unrelated previous-turn exclusion, ordinary conversation, multi-concept explanation, end-to-end reconstruction, similar-but-unrelated concepts not merged, semantic similarity never counts as factual verification. | `reconstruction_engine.py`, `test_ai21_reconstruct.py`, `run_tests.py`, docs |

Tests: `test_ai21_reconstruct.py` added to `book-reader\run_tests.py`.  
If a phase needs a file outside this list → **stop and ask**.

## Test (unit, expected)

| Phase | Expected |
|-------|----------|
| 1 | Intent classified correctly (paraphrases included); relevant concepts selected via semantic ranking; anchors preserved; empty stack handled; irrelevant knowledge excluded; contradiction awareness present; exact concept paths override misleading similarity |
| 2 | Intent-dependent ordering correct; multi-concept ordering logical; candidate generated from mock generator; generator failure handled; no invented source-verification status |
| 3 | Pronoun follow-up preserves subject; unrelated previous turns excluded via MiniLM matching + Python validity; ordinary conversation not forced into academic definitions; end-to-end reconstruction works; semantic similarity never treated as factual verification; full suite remains green |

Also: full `python run_tests.py` must stay green (37+ existing suites + AI21).

## Manual Testing

- Direct definition: answer from relevant concept knowledge.
- Follow-up question: preserve previous subject/reference.
- Comparison: account for both concepts.
- Multi-concept explanation: maintain logical connections.
- Ordinary conversation: do not force everything into academic definitions.
- No unsupported source claims: do not present unverified generated knowledge as verified.

## User Capabilities

Ask a question and receive a reconstructed response built from the AI20 stack, with intent detection (Python + MiniLM), relevant knowledge selection (Python + MiniLM), ordered presentation (Python + MiniLM signals), candidate generation (Python + Groq), and conversation continuity (Python + MiniLM) — validated by AI22 before delivery.

## Depends on
- AI20 Stack Engine (complete) — `stack_engine.py` provides the stack structure.
- `book-reader/semantic_helper.py` — existing MiniLM embeddings (`embed()`, `_load()`, `download()`).
- Not on AI22.

## Later (not this plan)
- AI22 acceptance/repair/reject pipeline.
- Reader UI integration.
- Live Groq calls (tests use mock generators).

## Out of scope
- Reader UI redesign.
- AI22 implementation.
- Unrelated AI17–AI20 rewrites.
- New memory architecture (reuse `semantic_helper.py`, do not create a duplicate).
- Silent source-note overwriting.
- Completion claims before actual tests.
- Treating MiniLM as a reasoning engine.

## Approval
**Approved:** 2026-12-29 06:25 (user: "Approved").

<!-- POPULATE-DOC-SYNC-AI21 -->

## Current Implementation Position

**Documentation synchronized:** 2026-12-29 07:00

### Verified baseline

- AI21 Phase 1 (AI21.1–2): built 2026-12-29 06:45.
- AI21 Phase 2 (AI21.3–4): built 2026-12-29 06:55.
- AI21 Phase 3 (AI21.5): built 2026-12-29 07:00.
- `identify_intent()` — Python structural rules + MiniLM semantic matching. Classifies definition, enumeration, comparison, explanation, ordinary_conversation. Paraphrase recognition via MiniLM; graceful degradation when MiniLM unavailable.
- `select_knowledge()` — Python structural filtering + MiniLM semantic relevance ranking. Anchor preservation, empty-stack handling, contradiction awareness, exact concept path override.
- `order_response()` — Python hard ordering rules per intent + MiniLM relatedness signals for grouping hints. Contradictions surfaced after ordered content.
- `generate_candidate()` — Python builds knowledge-constrained prompt; Groq (or injected mock generator) produces candidate; generator failure handled gracefully; no invented source-verification status; optional MiniLM semantic coverage signal.
- `resolve_continuity()` — Python reference/state tracking + MiniLM previous-turn matching. Pronoun follow-up resolution, subject continuity, unrelated-turn exclusion.
- `reconstruct()` — full orchestrator: identify_intent -> select_knowledge -> order_response -> generate_candidate -> resolve_continuity.
- Tests: `test_ai21_reconstruct.py` — 34 tests all pass (18 Phase 1 + 11 Phase 2 + 5 Phase 3).
- AI20 tests remain green.

### Completed implementation — Phase 1 (historical)

1. Intent identification built (Python structural rules + MiniLM semantic matching via `semantic_helper.py`).
2. Relevant concept selection built (Python filtering + MiniLM semantic relevance ranking).
3. Component selection with anchor preservation built.
4. Empty-knowledge handling built.
5. Contradiction awareness built.
6. test_ai21_reconstruct.py created with 18 tests.
7. Full test suite run — AI20 + AI21 green.
8. Completion records updated after verification.

### Completed implementation — Phase 2 (historical)

1. Response ordering built (Python hard ordering rules + MiniLM relatedness signals).
2. Definition order: definition -> purpose -> attributes -> behaviours -> relationships.
3. Comparison order: comparison branches + comparison links.
4. Explanation order: purpose -> definition -> behaviours -> attributes.
5. Enumeration order: enumeration items + purposes.
6. Ordinary conversation: statements without forced academic structure.
7. Candidate generation built (Python prompt + Groq/mock generator).
8. Generator injection for offline tests; generator failure handled gracefully.
9. No invented source-verification status (always False).
10. Optional MiniLM semantic coverage signal (similarity ≠ truth).
11. Contradiction notes surfaced after ordered content.
12. test_ai21_reconstruct.py extended with 11 Phase 2 tests (29 total).
13. Full test suite run — AI20 + AI21 green.
14. Completion records updated after verification.

### Completed implementation — Phase 3 (historical)

1. Conversation continuity built (Python reference/state tracking + MiniLM previous-turn matching).
2. `resolve_continuity(candidate, context)` — pronoun follow-up resolution, subject continuity, unrelated previous-turn exclusion.
3. MiniLM ranks previous turns by semantic relevance to current question.
4. Python resolves candidate references against conversation state and structure.
5. Unrelated turns excluded from response context.
6. Graceful degradation when MiniLM unavailable (structural resolution only).
7. `reconstruct()` orchestrator completed: identify_intent -> select_knowledge -> order_response -> generate_candidate -> resolve_continuity.
8. test_ai21_reconstruct.py extended with 5 Phase 3 tests (34 total).
9. Full test suite run — AI20 + AI21 green.
10. Completion records updated after verification.

### Implementation files

- book-reader/reconstruction_engine.py (new — imports `semantic_helper` for MiniLM)
- book-reader/test_ai21_reconstruct.py (new)

### Documentation after verification

- docs/4-ai/AI21-reconstruction-engine_plan.md
- docs/4-ai/AI21-reconstruction-engine_roadmap.md
- docs/4-ai/AI21-reconstruction-engine_done.md
- CBC PEDIGREE.md
- CHANGELOG.md

### Required verification (all phases)

- Definition order correct.
- Comparison order accounts for both concepts.
- Multi-concept explanation maintains logical connections.
- Candidate generation with mock generator works.
- Generator failure handled gracefully.
- No invented source-verification status.
- Semantic similarity never counts as factual verification.
- Pronoun follow-up preserves subject.
- Subject continuity across turns.
- Unrelated previous-turn exclusion.
- Ordinary conversation not forced into academic definitions.
- End-to-end reconstruction works.
- Existing AI20 tests remain green.
- Full run_tests.py remains green.

### Completion gate

AI21 complete — all five operations (AI21.1–5) implemented and tested.

Source baseline: Populate_Source.pdf, pages 1254–1256 and 1267–1268.
