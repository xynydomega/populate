# AI17 Componentialisation Pipeline - Phases 1-2

**Built:** 2026-12-25 (approved 2026-12-25). Comparison with the book pending.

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
Groq componentialisation, checking and saving (phases 3-5).
