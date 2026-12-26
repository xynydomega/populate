# B8 — SQLite storage (P1) ✅

**Feature:** Book Reader
**Completed:** 2026-12-22

## What was done
- Single `books.db`: `books`, `progress`, `settings`, `marks` tables
- Chapters stay a JSON blob in `books.data`; original uploads kept on disk for OCR re-parse
- Startup migration: legacy `books/*/book.json` + `progress.json` → DB; JSON removed, `original.*` kept
- `_load_book/_save_book/_load_progress/list/delete/save_progress` + settings GET/PUT DB-backed; API shapes unchanged
- Frontend unchanged (same endpoints)

## Code
- `book-reader\db.py` (schema + migration + marks helpers)
- `book-reader\app.py` — handlers wire to db
- `book-reader\test_br14_database.py`

## Verified
- `python run_tests.py` → **ALL 8 SUITES PASSED** (includes `test_br14_database.py`)

## Plan sheet:
`..\..\docs\1-book-reader\BR14-database_plan.md`

**Status:** B8 complete. Foundation for B11 marks.
