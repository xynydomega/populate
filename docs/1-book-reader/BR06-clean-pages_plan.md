# Clean pages + trusted TOC — B1d

**Feature:** Book Reader · **Part of:** C.B.C → `Book reader`
**Status:** ✅ done — tests passed (`test_br02_page_numbers.py` + `test_br03_save_resume.py`), real books verified: NOU107 24 junk chapters → 17 clean, Gardens 32 unchanged
**Type:** B1c follow-up (user report: NOU107 re-upload sidebar full of quiz questions/labels)

---

## What it is

Two real-book problems after B1c:

1. **Junk bookmarks** — NOU107's PDF outline puts quiz questions and boilerplate labels at the SAME level as real units (`1. Which institution is … university?` lvl2 p30, `Unit Structure` lvl2 p92, `Reflective Thinking` lvl2 p236) → they become chapters in the sidebar (24 chapters, ~8 junk)
2. **Same-page inversion** — at p92 both `UNIT 2: SPEAKING` and `Unit Structure` start the same page; the keep-later rule dropped the real heading → chapter mislabeled `Unit Structure`
3. **Page numbers in text** — leading/trailing page-number lines (`7`, `- 42 -`, `Page 12 (of 30)`, roman `ii`) still sit at page edges inside chapters

## What it does

1. **Junk filter** (`_is_junk_entry` + `_JUNK_LABELS`) — drop TOC entries whose title: ends with `?` (any level), matches `^\d{1,2}\.\s` and is >45 chars (numbered questions, any level), or is a known label (`Unit Structure`, `Reflective Thinking`, `Self-Assessment…`, `Ice Breaker`) at level ≥2. Applied before tree build, so dropped entries never enter the parent stack
2. **Page-text cross-check** (`_page_has_heading`) — a level ≥2 boundary is only valid if its normalized title (or first 40 chars) appears as a substring of its start page's text; titles <8 chars pass automatically (too generic to match). Guards: applied only if ≥2 entries survive AND they are ≥50% of the list (protects sparse/odd outlines like lvl1-only bookmarks that are never printed)
3. **Sanitization pipeline** in `_split_by_outline`: dot-leader → junk → cross-check; each stage only replaces the list if ≥2 entries survive
4. **Page-number stripping** (`_pageless`, `_PAGE_EDGE_RE`, `_strip_page_numbers`) — first/last line of each page only (content never touched mid-page): bare digits, `- 7 -`, `Page 12 (of N)`, roman numerals `ii..viii` (≥2 chars, both cases). Wired in `_parse_pdf` after `_strip_repeated_lines`, which now counts/strips by `_pageless` key (min length 3) so `MY HEADER 42` on page 42 → key `MY HEADER` → caught as a running header
5. **Same-page inversion fix** — junk pre-filter removes `Unit Structure` before the tree/same-page rules run, so `UNIT 2: SPEAKING` (same page) survives and keeps its range

---

## Steps

| # | Step | Where |
|---|------|-------|
| 1 | `_JUNK_LABELS`, `_is_junk_entry`, `_page_has_heading` | `parsers.py` |
| 2 | Sanitization pipeline (dot-leader → junk → cross-check + guards) in `_split_by_outline` | `parsers.py` |
| 3 | `_pageless`, `_PAGE_EDGE_RE`, `_strip_page_numbers`; key-based `_strip_repeated_lines`; wire both into `_parse_pdf` | `parsers.py` |
| 4 | Tests: junk filter, same-page structural, cross-check, page-number (header/trailing/edge/pipeline) | `test_br02_page_numbers.py` |
| 5 | Verify real books + regenerate `book.json` + remap progress by page | NOU107, Gardens |
| 6 | This sheet + C.C + build sheet tick | C.C |

---

## Outcome when successful

1. NOU107 sidebar: course guide + 16 Unit chapters — zero questions, zero labels, `UNIT 2: SPEAKING` correctly labeled
2. Every chapter/page edge free of page-number lines; running headers gone; body content untouched (1866 chars/page vs ~1937 with header junk before)
3. Gardens of the Moon: still 32 chapters, zero regression
4. All B1/B1b/B1c/B2 tests pass

---

## Notes

- `parsers.py` change → **server restart required**; both existing books were re-parsed in place (no re-upload needed) and saved progress remapped by page
- Progress remap: NOU107 ch0 → ch0 (Course Guide), Gardens ch5 `BOOK ONE — PALE` → ch5 `CHAPTER ONE` (same pages, sentence 0)
