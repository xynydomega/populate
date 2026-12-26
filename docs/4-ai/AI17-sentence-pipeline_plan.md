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

**2026-12-26 15:09 (user decision): Stages B-D SKIPPED. Going straight to AI18.** Rationale: Stage A machinery (parse → group → Groq → check → save → refine) already generalizes; folder placement (AI18) is the next bottleneck. B-D may return later as their own plans if needed.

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

**2026-12-26 14:37: phase 3 approved by user. Building.** `groq_interpreter.py` (new): one Groq call per group (every item still reaches Groq); JSON progress file so reruns resume; components keep their source sentences. Memory untouched (phase 4). Tests extend `test_ai17_sentence_pipeline.py` with a fake Groq callable.

**2026-12-26 14:41: phase 3 built.** `groq_interpreter.componentialise(groups, call_fn, progress_path)`: prompt lists `[id] sentence` lines, expects JSON components (kind/text/sentence_ids); bad kinds and unknown-id components dropped; each kept component carries its original source sentences (unverified). Progress JSONL (`data\ai17_progress.jsonl`) keyed by group hash — rerun makes no new calls. Tests: fake Groq (fenced JSON, bogus id, bad kind) passed; full suite **31/31**. Phase 4 (check + save) needs approval. 🧪 Manual test pending: user has not tested phases 2–3 (2026-12-26 14:44).

**2026-12-26 14:46: phase 4 approved by user. Building.** `relationship_validator.py` (new): references exist in the full item list; numbers/units in a component appear in its cited sources; negation matches sources. `relationship_store.py` (new, uses `notes.py`): merge duplicates (kind + normalized text) with count + first encounter; one note per heading (definition/purpose fields, attributes, relationships, `verified: false`, traceability extras); rerun is a no-op for unchanged notes. User manual-tests phases 2–3 tomorrow.

**2026-12-26 14:50: phase 4 built.** `relationship_validator.check_components(records, items)`: unknown ids, numbers/units absent from cited sources, and negation mismatches are rejected with reasons. `relationship_store.save_components(records, items, root, subject)`: duplicates merge (kind + normalized text) with count + first encounter; one unverified note per heading (`data\notes\<subject>\<heading>\`), traceability in `ai17_components`; rerun changes nothing. Tests: bad refs/number/negation rejected, duplicate merged (count 2), rerun no-op; full suite **31/31**. Phase 5 (refine) needs approval. 🧪 Manual tests phases 2–4 pending (user, tomorrow).

**2026-12-26 14:58: phase 5 approved by user. Building.** Refinement machinery in the existing files (per plan): (1) `relationship_store._merge` records **every occurrence location** (sentence id + page, first-seen order) on the single merged statement — count still counts instances, so a statement seen 9 times lists all 9 locations (distinct sentences) and is recorded once; (2) `groq_interpreter.run_unit(...)` reruns one unit end-to-end (parse → group → Groq → check → save) with adjustable grouping threshold and prompt builder, so instructions/grouping can be tuned and the same unit re-run idempotently; (3) `componentialise` accepts a custom `prompt_fn`. Manual tests (phases 2–4) deferred to later today/tomorrow by user — tuning values follow those results. 🧪 still pending.

**2026-12-26 15:02: phase 5 built.** Duplicates now record every occurrence location (distinct sentence id + page, first-seen order) alongside the instance count — the statement is stored once with all its places, so a reader/LLM can say which occurrence it means. `run_unit(...)` reruns a unit end-to-end (parse → group → Groq → check → save) with adjustable `threshold`/`embed`/`prompt_fn`; Groq progress resumes and the store stays idempotent. Tests: occurrences asserted; end-to-end rerun (fakes) passes with zero new calls on rerun; suite **31/31**. Stage A complete pending manual tests (later today/tomorrow, user).

**2026-12-26 15:09: AI17 feature complete (Stage A). Stages B-D skipped by user decision — next is AI18 (componentialisation engine).**
