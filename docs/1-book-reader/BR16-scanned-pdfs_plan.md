# B10 — OCR for scanned PDFs (P2)

**Part of:** Book Reader build sheet → B10 (P2)
**Date:** 2026-12-22
**Status:** ✅ done — `test_br16_scanned_pdfs.py` passes

---

## Goal

Scanned PDFs (no text layer) either OCR cleanly or fail gracefully with a clear warning.

---

## Reality check

- **No tesseract on this machine**; Docker image can `apt-get install tesseract-ocr`
- Design: **optional, graceful**

---

## Design

1. **Detect "no text layer":** PDF where pages yield ~0 extractable chars (sample first N pages)
2. **If `pytesseract` + binary available** → OCR each page (render @150dpi via pymupdf, `image_to_string`), feed text into normal pipeline (page numbers preserved)
3. **If not available** → parse succeeds with
   `warning: "Scanned PDF — no text found. Install Tesseract OCR to read it."`
   returned in status/book meta; UI toasts it
4. `requirements.txt` += `pytesseract` (harmless without binary)

---

## Tests (`test_br16_scanned_pdfs.py`)

- text PDF → never triggers OCR path
- empty-text PDF → graceful warning path
- OCR helper import-safe without tesseract binary
- Ends with `ALL B10 TESTS PASSED`

---

## Order

1. Plan sheet + build sheet tick
2. Detection helper + optional OCR path + warning
3. Docker: apt-get tesseract-ocr
4. Tests → run test_b10 + full regression
5. C.C log
