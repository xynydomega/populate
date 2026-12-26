# B11 — Bookmarks + highlights (P2, needs B8) ✅

**Feature:** Book Reader
**Completed:** 2026-12-22

## What was done
- DB-backed `marks` table (created in B8): `id, book_id, chapter, sentence, kind, created`
- API: `GET /api/books/{id}/marks`, `POST /api/books/{id}/marks` (dedupe on same position), `DELETE /api/books/{id}/marks/{id}`
- UI (mobile-first): 🔖 toolbar button → Marks panel over reading area; "+ Bookmark here"; tappable list → jump; Highlight mode toggle → tap sentence to add/remove `.hl` highlight; highlights render on chapter open
- Highlight style: `.hl` yellow via CSS var

## Code
- `book-reader\app.py` — marks GET/POST/DELETE endpoints
- `book-reader\db.py` — `list_marks`/`add_mark`/`delete_mark`
- `book-reader\static\index.html` — marks panel, highlight mode, `.hl` class
- `book-reader\test_br17_bookmarks.py`

## Verified
- `python run_tests.py` → **ALL 10 SUITES PASSED** (includes `test_br17_bookmarks.py`)

## Plan sheet:
`..\..\docs\1-book-reader\BR17-bookmarks_plan.md`

**Status:** B11 complete. Remaining P2: B12 phone bottom-bar.
