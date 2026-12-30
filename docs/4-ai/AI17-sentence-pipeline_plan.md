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

---

## Fix plan — componentialise API repair (written 2026-12-28 12:06 · **Approved 2026-12-28 15:07**)

**Status:** approved 2026-12-28 15:07. **Built 2026-12-28 15:25.** Full suite **36/36**.

**Problem.** The uncommitted rewrite of `groq_interpreter.py` ("check memory folders first, batches of 5") changed `componentialise` from `(groups, call_fn, progress)` to `(sentence_ids, items, call_fn, ...)`, but the test still uses the old API, so it crashes at phase 3. Verified 2026-12-28: phase 4 passes as-is; phase 5 fails (whole-batch citation keeps the bogus component → `accepted 8≠4`, `merged 2≠1`; notes-check marks everything done after one save → rerun returns no records → `unchanged 0≠1`).

**Design (user chose Option A, 2026-12-28):** keep the memory-check + batch-of-5 direction, but batch from MiniLM groups — MiniLM groups related sentences, any group larger than 5 is split into chunks of ≤5, so Groq always sees sentences that belong together and the approved pipeline (`Python → MiniLM → Groq → check → notes`) still holds.

### Build Plan

| # | Step | Files |
|---|---|---|
| 1 | Rewrite `componentialise(groups, items, call_fn=None, progress_path, root, batch_size=5, prompt_fn=None)`: split groups into chunks of ≤5 (public helper `batch_groups(groups, batch_size)`); per batch — reuse from progress if its key is there, else skip Groq if **all** its ids are already in notes, else call. Prompt lists real `[id] text` lines again (plus an id-less `[PREVIOUS SENTENCE]` line); keep only components citing ids inside the batch; drop components left with none; attach `sources` (id/text/page). Record = `{"key", "sentence_ids", "components"}`; write progress **only after a successful call** (failed call → print warning, no write, batch retried next run). Fix the done-check: new `_done_ids(root)` = ids found in any note's `ai17_components` (`sentence_ids` + `occurrences`); delete broken `_is_componentised`/`_get_unfinished`. Restore book/chapter context line and `prompt_fn(batch_items)` override. | `book-reader\groq_interpreter.py` |
| 2 | Rewire `run_unit`: `groups = detector.group_items(items, embed, threshold)` → `componentialise(groups, items, ...)`; summary returns `"groups"` = MiniLM group count and `"batches"` = Groq call count. | same file |
| 3 | Update the test: phase 3 uses the new API (one call per batch via `batch_groups`, every item id covered, `sources` match items, bogus id + bad kind dropped, batches ≤5, rerun = no new calls + equal records); add memory-check tests (note covering all ids → 0 calls; partial note → only uncovered batches called); add failure-injection test (raising batch writes no progress, is retried); phase 5 asserts against `out["batches"]`. Phases 1-2 and 4 stay unchanged (verified passing). | `book-reader\test_ai17_sentence_pipeline.py` |
| 4 | Delete the two broken untracked scratch probes at the repo root. | `test_groq_impl.py`, `test_run_unit.py` (delete) |
| 5 | Docs: this plan's status, `AI17-sentence-pipeline_done.md`, `CBC PEDIGREE.md`, `CHANGELOG.md`, `run_tests.py` comment ("phases 1-2" → "phases 1-5"). | docs + `book-reader\run_tests.py` |

### Test
`python test_ai17_sentence_pipeline.py` then full `python run_tests.py` — all suites pass.

### Manual Testing
Run `run_unit` on PHY101 Unit 3 with the real Groq key (this also covers your pending phases 2-4 manual test): notes appear under `data\notes\Physics\`, rerun makes no new Groq calls, one transient failure is retried on the next run.

### User Capabilities
Rerun a unit any time: already-saved sentences are skipped, batches are small and related, failures don't lose progress.

### Known limits
- A batch that is *partly* in notes (progress file lost) is re-sent whole — simple, keeps progress keys stable.
- Yesterday's prototype wrote `data\ai17_progress.jsonl` in the old shape; stale entries are ignored, but delete that file for a clean Unit 3 start.

**2026-12-28 15:25: fix built (all 5 steps).** `groq_interpreter.py` rewritten: `batch_groups` splits MiniLM groups into ≤5 batches; prompt carries real `[id] text` lines + id-less `[PREVIOUS SENTENCE]`; per batch — progress replay → notes-complete skip → Groq call; only in-batch citations kept with `sources`; progress written only after a successful call (failure → warning, no write, retried next run); `_done_ids(root)` replaces the broken done-checks; `run_unit` returns `"groups"` and `"batches"` (Groq call count). Test: new phase-3 API asserts (one call per batch, full id coverage, sources match, ≤5, resume equality), memory-check tests (full cover → 0 calls, partial → only uncovered batches), failure injection (raising batch → no progress line, retried); phase 5 asserts `out["batches"]`. Scratch probes `test_groq_impl.py`/`test_run_unit.py` deleted; `run_tests.py` comment → "phases 1-5". Full suite **36/36** (AI17 FAIL cleared).
