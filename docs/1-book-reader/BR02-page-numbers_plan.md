# Page numbers + real TOC — B1

**Feature:** Book Reader · **Part of:** C.B.C → `Book reader`
**Status:** ✅ done — tests passed (`test_br02_page_numbers.py`)
**Estimate:** 4–6 h

---

## What it is

The P0 "Page numbers for PDFs + real table of contents". A PDF reader that can't tell you the page isn't a real PDF reader — this fixes that.

## What it does

- **Real TOC:** PDFs with an embedded outline are split by it — chapter titles come from the book itself, not regex guessing; falls back to heading detection, then page chunking
- **Chapter pages:** every chapter gets `page_start` / `page_end`
- **Sentence pages:** the API knows which page each sentence is on, so the reader can show the page while you read or listen
- **UI:** page badges in the sidebar, page range under the chapter title, current page in the progress bar

---

## Steps

| # | Step | Where |
|---|------|-------|
| 1 | **Page offsets** — join PDF pages into one text while recording the character offset where each page starts; helper maps any offset → page number | `parsers.py` |
| 2 | **Segments** — slice each chapter at page boundaries into `segments: [{page, text}]` so page info survives chapter splitting, cleaning and merging | `parsers.py` |
| 3 | **Real TOC** — read `doc.get_toc()`; pick the top level with ≥2 entries; split chapters by outline page ranges; fall back to heading regex (now span-aware), then per-page chunking | `parsers.py` |
| 4 | **Meta** — `parse_book` returns `{title, pages}`; book stores total `page_count` | `parsers.py` → `app.py` |
| 5 | **API** — summary/get_chapter expose `page_start`, `page_end`, `sentence_pages` (built from segments at upload); AI cleanup clears sentence pages since it rewrites the text | `app.py` |
| 6 | **UI** — sidebar `p. 12–18` badges, header "Pages 12–18 of 340", progress label `- p. 14` | `index.html` |
| 7 | **Tests + docs** — `test_br02_page_numbers.py`: TOC pdf, heading-only pdf, TXT regression, API + TTS; tick B1 in build sheet + `docs\1-book-reader\BR02-page-numbers_done.md` | tests + C.C |

---

## Outcome when successful

1. Upload a PDF with an outline → sidebar chapter titles match the book's real table of contents
2. Each chapter shows its page range in the sidebar and under the reading title
3. While reading/listening, the progress bar shows the current sentence's page (`- p. 14`)
4. PDFs without an outline still work via heading detection with correct page mapping
5. TXT/EPUB/DOCX unchanged
6. `test_br02_page_numbers.py` → all green; build sheet + C.C updated

---

## Notes

- PDFs uploaded before B1 must be re-uploaded to get page data
- Sentence pages come from per-page segments; a sentence split across a page boundary is counted at the page where it starts
