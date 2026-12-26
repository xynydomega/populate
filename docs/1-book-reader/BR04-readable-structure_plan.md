# Readable structure — B1b

**Feature:** Book Reader · **Part of:** C.B.C → `Book reader`
**Status:** ✅ done — tests passed (`test_br02_page_numbers.py` + `test_br03_save_resume.py`), dry-run on Gardens of the Moon: 14 mega-chapters → 36 reading-sized chapters
**Estimate:** 4–6 h
**Type:** B1 hardening (does NOT replace B1 — page data stays as verified)

---

## What it is

Fixes the "everything is jumbled" report on real PDFs: garbled characters, out-of-order text, running headers repeated every page, mega-chapters (BOOK ONE = 125 pages of wall-of-text), and a flat sidebar with no structure. Plus the approved resume hardening.

## What it does

1. **Clean text** — reading order enforced, broken characters repaired, running headers/footers stripped
2. **Real granularity** — split by the finest TOC level (chapter, not BOOK); anything still huge is sub-split at page boundaries
3. **Expandable sidebar** — outline tree: sections → subchapters, page badges, current branch highlighted
4. **Page breaks in text** — subtle `— p. 42 —` divider wherever the page changes
5. **Resume hardened** — scroll tracking, save on tab close, Stop no longer wipes the spot

---

## Steps

| # | Step | Where |
|---|------|-------|
| 1 | Diagnose order anomalies; switch PDF extraction to `sort=True` (top-to-bottom reading order) | `parsers.py` |
| 2 | Character repair pass: replacement chars, mojibake, smart quotes/dashes (`BOOK ONE ? PALE` → `BOOK ONE — PALE`) | `parsers.py` |
| 3 | Strip running headers/footers — lines repeating across many pages | `parsers.py` |
| 4 | Split by finest TOC level with ≥2 entries (chapter-level when the PDF has it) | `parsers.py` |
| 5 | Cap chapter size: > ~40k chars → sub-split at page boundaries (page numbers stay correct) | `parsers.py` |
| 6 | Expose `level` + `outline` tree in the API summary | `app.py` |
| 7 | Expandable sidebar tree (▸ sections → children, indented, page badges) | `index.html` |
| 8 | Inline page dividers from `sentence_pages` | `index.html` |
| 9 | Resume hardening: scroll-position save (debounced), `sendBeacon` on tab close, Stop keeps spot | `index.html` |
| 10 | Tests (`test_pages` extended + `test_progress` re-run) + this sheet + C.C | tests + C.C |

---

## Outcome when successful

1. Chapters are reading-sized (not 125-page walls) and the sidebar is an expandable outline with page numbers
2. Text reads in order, characters are clean, no repeated headers every page
3. Page dividers visible in the text — you always know where you are
4. Scrolling counts as reading → close app → reopen → Resume prompt at the right spot
5. All existing B1/B2 tests still pass (page data unchanged)

---

## Notes

- Steps 1–6 change `parsers.py` → server restart required (running without `--reload`)
- Steps 7–9 are frontend → instant
- Progress made by: user report on *Gardens of the Moon* (594p PDF)
