# B1d — Clean pages + trusted TOC ✅

**Feature:** Book Reader
**Completed:** 2026-12-21

## What was done
- **Junk bookmark filter** (`parsers.py::_is_junk_entry` + `_JUNK_LABELS`): TOC entries ending in `?`, numbered questions (`^\d{1,2}\.\s`, >45 chars), and labels (`Unit Structure`, `Reflective Thinking`, `Self-Assessment…`, `Ice Breaker` at lvl ≥2) never become chapters — dropped before the tree build so they can't enter the parent stack
- **Page-text cross-check** (`_page_has_heading`): a lvl ≥2 boundary is valid only if its title appears in its start page's text (titles <8 chars pass; guard: ≥2 survivors AND ≥50% of entries, else the whole check is skipped — lvl1 bookmarks are never printed and are exempt)
- **Sanitization pipeline** in `_split_by_outline`: dot-leader → junk → cross-check, each stage applied only if ≥2 entries survive
- **Page-number stripping** (`_pageless`, `_PAGE_EDGE_RE`, `_strip_page_numbers`): first/last line per page only — bare digits, `- 7 -`, `Page 12 (of N)`, roman `ii..viii`; `_strip_repeated_lines` now keys on `_pageless` (min len 3) so `MY HEADER 42` on page 42 is caught as a running header; wired into `_parse_pdf`
- **Same-page inversion fix**: junk pre-filter removes `Unit Structure` before the same-page rule, so `UNIT 2: SPEAKING` (p92) survives and keeps its range

## Code
- `book-reader\parsers.py` — `_JUNK_LABELS`, `_is_junk_entry`, `_page_has_heading`, `_pageless`, `_PAGE_EDGE_RE`, `_strip_page_numbers`, `_strip_repeated_lines` rewrite, sanitization pipeline in `_split_by_outline`
- `book-reader\test_br02_page_numbers.py` — 5 new test blocks (junk filter, same-page structural, cross-check, page-number suite)

## Verified
- `test_br02_page_numbers.py` → **ALL B1 TESTS PASSED**; `test_br03_save_resume.py` → **ALL B2 TESTS PASSED**
- **NOU107** (`books\8b1efc099778`): 24 chapters (8 junk) → **17 clean** — course guide p1–11 + 16 Unit chapters, zero junk titles, zero page-number lines at edges, contiguous p1–272, `UNIT 2: SPEAKING` correctly labeled (was `Unit Structure`); quiz questions absorbed into their units
- **Gardens of the Moon** (`books\308ef174ffa3`): still **32 chapters**, zero regression
- Content intact: 1866 chars/page (was ~1937 incl. headers → ~71 chars/page of header junk removed), running-header lines: 0
- Both `book.json` regenerated in place (no re-upload needed); progress remapped by page: NOU107 ch0→ch0, Gardens ch5 `BOOK ONE — PALE`→ch5 `CHAPTER ONE`

**Plan sheet:** `..\..\docs\1-book-reader\BR06-clean-pages_plan.md`

**Note:** `parsers.py` change requires a server restart; existing books were re-parsed in place, so a restart + refresh shows the new sidebar immediately.
