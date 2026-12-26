# B10 — OCR for scanned PDFs (P2) ✅

**Feature:** Book Reader
**Completed:** 2026-12-22

## What was done
- Detect no text layer (sample first 5 pages)
- If tesseract available → OCR @150dpi via pymupdf + pytesseract into normal pipeline
- If not → parse succeeds with warning on status + book meta; UI toasts it
- Docker: `apt-get install tesseract-ocr`; requirements += `pytesseract`, `pillow`
- Text PDFs never trigger OCR

## Code
- `book-reader\parsers.py` — `_ocr_available`, `_ocr_page`, `_pdf_has_text_layer`, `_parse_pdf` warning path
- `book-reader\app.py` — warning on status + `_summary`
- `book-reader\static\index.html` — toast warning
- `book-reader\Dockerfile`, `requirements.txt`
- `book-reader\test_br16_scanned_pdfs.py`

## Verified
- `python run_tests.py` → **ALL 9 SUITES PASSED** (includes `test_br16_scanned_pdfs.py`)

## Plan sheet:
`..\..\docs\1-book-reader\BR16-scanned-pdfs_plan.md`

**Status:** B10 complete. Remaining P2: B11 bookmarks/highlights, B12 phone bottom-bar.
