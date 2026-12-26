# B9 — HTML files (P2) ✅

**Feature:** Book Reader
**Completed:** 2026-12-22

## What was done
- `ALLOWED_EXT` += `.html .htm`; frontend `accept` += `.html,.htm`
- `parsers._parse_html` via `lxml.html`: h1–h6 → chapter candidates, body → cleanup pipeline
- Drops `<script>`, `<nav>`, `<footer>` junk; sentences from `<p>` blocks

## Code
- `book-reader\parsers.py` — `_parse_html`
- `book-reader\app.py` — ALLOWED_EXT
- `book-reader\static\index.html` — accept attr
- `book-reader\test_br15_html_files.py`

## Verified
- `python run_tests.py` → **ALL 9 SUITES PASSED** (includes `test_br15_html_files.py`)

## Plan sheet:
`..\..\docs\1-book-reader\BR15-html-files_plan.md`

**Status:** B9 complete.
