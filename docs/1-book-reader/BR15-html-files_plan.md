# B9 — HTML files (P2)

**Part of:** Book Reader build sheet → B9 (P2)
**Date:** 2026-12-22
**Status:** ✅ done — `test_br15_html_files.py` passes

---

## Goal

Accept `.html` / `.htm` uploads and parse them into chapters + sentences.

---

## Changes

- `ALLOWED_EXT` += `.html .htm`; frontend `accept` += `.html,.htm`
- `parsers._parse_html` via `lxml.html` (already a dep):
  - headings h1–h6 → chapter candidates (reuse outline/heading machinery)
  - body text → cleanup pipeline
  - drop `<script>`, `<nav>`, `<footer>` and other junk
- sentences extracted from `<p>` blocks

---

## Tests (`test_br15_html_files.py`)

- `.html` accepted, splits on `<h1>` into chapters with correct titles
- sentences extracted from paragraphs
- script / nav / footer content must not appear in sentences
- Ends with `ALL B9 TESTS PASSED`

---

## Order

1. Plan sheet + build sheet tick
2. Parser + ALLOWED_EXT + frontend accept
3. Tests → run test_b9 + full regression
4. C.C log
