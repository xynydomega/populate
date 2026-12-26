# P1 + P2 batch — SQLite, HTML, OCR, bookmarks, phone bar

**Part of:** Book Reader build sheet → B8–B12
**Date:** 2026-12-22
**Scope:** user decision — build P1 (SQLite) AND all P2 extras before FEATURE-COMPLETED.md

---

## B8 — SQLite storage (P1) ★ foundation for B11

**Current:** each book = `books/{id}/book.json` + `progress.json` + `original.{ext}`; settings = `.preferences.json`.
**Target:** one `books.db` — everything queryable in one place.

Schema:
```sql
books(id TEXT PK, title, format, uploaded REAL, pages INT, data TEXT)   -- data = full book JSON (chapters…)
progress(book_id TEXT PK, chapter INT, sentence INT, updated REAL)
settings(key TEXT PK, value TEXT)                                        -- single row 'prefs'
marks(id INTEGER PK AUTOINC, book_id, chapter INT, sentence INT, kind TEXT, created REAL)
  -- kind: 'bookmark' | 'highlight'  (B11)
```

Design decisions:
- Chapters stay a JSON blob (`data`) — dozens of books, not millions; avoids risky normalization; search/TTS unchanged
- **Original uploaded files stay on disk** (`original.{ext}`) — dead weight today, but lets OCR (B10) re-parse scanned PDFs later; DB is source of truth for reading
- **Migration on startup:** glob `books/*/book.json` → import to DB (book + progress) → remove the two JSON files, keep `original.*`
- `_load_book/_save_book/_load_progress/list/delete/save_progress` + settings GET/PUT → DB-backed, API shapes unchanged
- Frontend: **no changes** (same endpoints)

## B9 — HTML files (P2)

- `ALLOWED_EXT` += `.html .htm`; frontend `accept` += `.html,.htm`
- `parsers._parse_html` via `lxml.html` (already a dep): headings h1–h6 → chapter candidates (reuse existing outline/heading machinery), body text → cleanup pipeline
- Test: upload HTML with `<h2>` sections → chapters split correctly

## B10 — OCR for scanned PDFs (P2)

- Reality check: **no tesseract on this machine**; Docker image can `apt-get install tesseract-ocr`
- Design: **optional, graceful**
  - Detect "no text layer": PDF where pages yield ~0 extractable chars (sample first N pages)
  - If `pytesseract`+binary available → OCR each page (render @150dpi via pymupdf, `image_to_string`), feed text into normal pipeline (page numbers preserved)
  - If not available → parse succeeds with a `warning: "Scanned PDF — no text found. Install Tesseract OCR to read it."` returned in status/book meta; UI toasts it
- `requirements.txt` += `pytesseract` (harmless without binary)
- Test: mock/fake (no binary here) — assert graceful warning path + that a text PDF never triggers OCR

## B11 — Bookmarks + highlights (P2, needs B8)

API (all DB-backed):
- `GET /api/books/{id}/marks` → `{bookmarks: [...], highlights: [...]}`
- `POST /api/books/{id}/marks` `{chapter, sentence, kind}` → create (bookmark dedupes on same position)
- `DELETE /api/books/{id}/marks/{mark_id}`

UI (mobile-first):
- Toolbar 🔖 button → **Marks panel** (same overlay pattern as search; reading area only, sidebar stays)
  - "+ Bookmark here" (current position) + tappable list → jump
  - "Highlight mode" toggle → when ON, tapping a sentence in the reading area toggles its highlight (`.hl` yellow via CSS var), doesn't play; tap again removes
- Highlights render on chapter open from stored marks

## B12 — Phone bottom-bar (P2)

- `@media (max-width: 720px)`: fixed bottom bar = ‹ prev · ▶ play · next › + current chapter/percent; hide those buttons in the top toolbar on mobile; `.stage` gets bottom padding so content clears the bar
- Desktop unchanged; bar uses existing handlers (no new logic)

## Test plan
- `test_br14_database.py` — migration from legacy dirs, save/load/progress roundtrip, delete removes DB rows, settings in DB, marks table exists
- `test_br15_html_files.py` — HTML upload → chapters + sentences
- `test_br16_scanned_pdfs.py` — text PDF → no OCR path; empty-text PDF → warning; OCR helper import-safe without tesseract
- `test_br17_bookmarks.py` — marks CRUD + dedupe + jump data
- B12: JS/CSS balance check (visual)
- Full regression: `run_tests.py` (updated with new suites)
