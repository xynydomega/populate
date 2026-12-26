# AI17 Componentialisation Pipeline - Phases 1-2

**Built:** 2026-12-25 (approved 2026-12-25). Comparison with the book pending.

## Phase 3 (2026-12-26 14:41)
- `groq_interpreter.py`: one Groq call per group → JSON components (subject/concept/aspect/attribute/behaviour/purpose/relationship/definition/fact) with sentence IDs; sources kept verbatim (unverified); bogus ids/bad kinds dropped; JSONL progress with resume.
- Tests: extended `test_ai17_sentence_pipeline.py` (fake Groq) passed; suite **31/31**.
- Memory untouched. Phase 4 (check + save) not built — needs approval.
- 🧪 Manual test pending: user has not tested phases 2–3 (unit tests only, 2026-12-26 14:44). Phase 2 comparison ("pending" above) and a real Groq run both still to do.

## Phase 4 (2026-12-26 14:50)
- `relationship_validator.py`: rejects components with unknown sentence ids, numbers/units absent from cited sources, or negation mismatch (reasons listed).
- `relationship_store.py`: merges duplicates (kind + normalized text, count + first encounter), saves one unverified note per heading via `notes.py` with `ai17_components` traceability; rerun is a no-op.
- Tests: rejection/merge/idempotency passed; suite **31/31**.
- 🧪 Manual tests phases 2–4 pending (user, tomorrow). Phase 5 (refine) not built.

## Phase 5 (2026-12-26 15:02)
- Duplicates: merged entry now lists `occurrences` — every distinct location (sentence id + page, first-seen order) — next to the instance `count`; one stored statement, all its places.
- `groq_interpreter.run_unit(...)`: reruns a unit end-to-end with adjustable grouping (`threshold`/`embed`) and instructions (`prompt_fn`); progress resumes, store idempotent.
- Tests: occurrences + end-to-end rerun/no-new-calls passed; suite **31/31**.
- 🧪 Manual tests phases 2–5 pending (user: later today/tomorrow). Tuning follows those results. Stage A otherwise complete.

## Result (PHY101 Unit 3, Heat Measurement)
- 353 items: 298 sentences, 49 headings, 6 list items.
- groups: baseline 37, with MiniLM 41 | MiniLM time 12.1s
- MiniLM is useful for linking repeated ideas far apart; it changes grouping only a little.
- Formulas are garbled in the extracted text.

## Tests
ALL 30 SUITES PASSED

## Files
`sentence_parser.py`, `semantic_helper.py`, `relationship_detector.py`, `test_ai17_sentence_pipeline.py`, `run_tests.py`. Model in `models\minilm` (about 23 MB). Report: `data\extracts\unit_report.txt`.

## Not yet
Manual tests for phases 2–5 pending (see above).

**2026-12-26 15:09: user decision — AI17 Stages B-D skipped; next is AI18.** Stage A (phases 1-5) is the complete AI17 feature.
