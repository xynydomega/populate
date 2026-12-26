# AI17 Componentialisation Pipeline - Build Plan

## Status
- **2026-12-25:** docs approved. **Code not approved. Nothing built.**
- **Approved 2026-12-25: phases 1-2.** Manual check is by comparing results with the original book (no pre-marked pairs).

## Goal
Take any material and pick out its subject, concepts, aspects, attributes, behaviour, purpose, relationships, definitions and facts, each traceable to its source.

`Material -> Python (cut up) -> MiniLM (group) -> Groq (name the components) -> check -> note tree`

## Progression

| Stage | Material | Structure comes from |
|---|---|---|
| A | PHY 101, one unit (controlled test) | Units and modules |
| B | Blogs and articles | Headings, where present |
| C | Plain text | MiniLM grouping by meaning |
| D | Chat | Turns, plus MiniLM for topic changes |

Stages B-D get their own plans after A works.

## Build Plan (Stage A)

| Phase | Steps | Files |
|---|---|---|
| 1 Python | Sentences, headings, lists; stable ID, page, neighbours. Reuse book parsers and sentence splitting | `sentence_parser.py` (new) |
| 2 MiniLM | Download compact model (about 23 MB, onnxruntime); group related sentences; flag topic changes | `semantic_helper.py`, `relationship_detector.py` (new) |
| 3 Groq | Componentialise groups in batches; save progress; return JSON with sentence IDs | `groq_interpreter.py` (new) |
| 4 Check and save | Verify references, numbers, units and "not"; merge duplicates; record first encounter and count; add to note tree | `relationship_validator.py`, `relationship_store.py` (new), uses `notes.py` |
| 5 Refine | Adjust instructions and grouping; rerun the same unit | the files above |

Tests go in `test_ai17_sentence_pipeline.py`, added to `run_tests.py`. If another file needs changing, stop and ask.

## Rules
- Every sentence reaches Groq. MiniLM groups; it never discards.
- AI output is **unverified** and keeps the original sentence.
- Code checks the source exists, not that the meaning is right.
- Contradicting statements are both kept and flagged.
- "Fine-tune" means refining instructions and grouping, not training a model.
- Existing memory is untouched until phase 4.

## Test

| Phase | Expected |
|---|---|
| 1 | Every item traces back; same IDs on rerun |
| 2 | Finds the 20 related pairs the user marked; compared with neighbours-only |
| 3 | Valid JSON; components supported by source sentences |
| 4 | Bad references rejected; rerun adds nothing twice |
| All | Also run Unit 1 with headings removed; all suites pass |

## Manual Testing
1. Mark 20 related sentence pairs and 10 concepts in Unit 1 before the run.
2. Spot-check 10 notes against the book.

## User Capabilities
Turn one unit into traceable components.

## Later
Formula and figure images (positions marked now); chat extraction.

**2026-12-25:** phases 1-2 built. Comparison with the book pending. Phase 3 needs approval.

**2026-12-25:** paused after phase 2 for the BR20 book reader detour.
