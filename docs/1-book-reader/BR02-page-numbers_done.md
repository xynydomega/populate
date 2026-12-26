# B1 — PDF page numbers + real table of contents ✅

**Feature:** Book Reader
**Completed:** 2026-12-21

## What was done
- **Real TOC:** PDFs with an embedded outline are split by it (chapter titles come from the book itself); falls back to heading detection, then page chunking
- **Page numbers:** every chapter gets `page_start` / `page_end` + per-page segments
- **Per-sentence pages:** API returns `sentence_pages` so the reader knows the page of the sentence being read (AI cleanup clears them since it rewrites text)
- **UI:** page badges in sidebar (`p. 12–18`), page range under chapter title (`Pages 12–18 of 340`), current page in progress bar (`- p. 14`)

## Code
- `book-reader\parsers.py` — TOC split, page offsets, segments, meta dict
- `book-reader\app.py` — `pages`, page fields, `sentence_pages`
- `book-reader\static\index.html` — badges, header, progress label

## Verified
`book-reader\test_br02_page_numbers.py` → **ALL B1 TESTS PASSED**
- TOC pdf → chapters at pages 1, 2–3, 4 (titles from outline)
- Heading-only pdf → chapters mapped to pages 1, 2, 3
- TXT regression → 2 chapters, no pages, TTS WAV valid
- API → sentence pages span {2, 3} for chapter covering pages 2–3

**Note:** PDFs uploaded before B1 must be re-uploaded to get page data.

**Next component:** B2 — save progress + resume
