# B6 — API cleanup

**Part of:** Book Reader build sheet → B6
**Date:** 2026-12-22

## Audit findings

| # | Issue | Fix |
|---|-------|-----|
| 1 | `GET /api/search` (global search across all books) — **dead**: frontend only uses per-book `/api/books/{id}/search`; no test references it | Remove endpoint |
| 2 | `DELETE /api/books/{id}` on missing book → `FileNotFoundError` → **500** (should be 404) | Existence check → `HTTPException(404)` |
| 3 | Frontend: old `themeSelect`/`fontSizeSelect` handlers (localStorage-only, no server sync) still in file — **dead code**, overwritten later by the B4 `persistSettings()` handlers | Remove dead block |
| 4 | Error shape consistency — already good: every failure path raises `HTTPException` with `{"detail": ...}`; frontend `api()` reads `.detail` | Verify only, no change |

## What's NOT broken (verified during audit)
- All other 14 endpoints are used by the frontend
- Request models validate (`ProgressRequest` ge=0, `TTSRequest` bounds)
- Progress GET is embedded in book `_summary` — frontend only PUTs, no endpoint needed
- Settings roundtrip + corrupt-file fallback (B4 tests)

## Changes
- `book-reader/app.py` — delete `search_books` + its route; guard `delete_book`
- `book-reader/static/index.html` — delete dead settings handler block
- `book-reader/test_br11_api_cleanup.py` — old search gone (404), delete missing → 404, delete real → gone from list, endpoint smoke test

## Tests
- `test_br11_api_cleanup.py` + full regression: `test_br10_drag_drop.py`, `test_br09_settings.py`, `test_br08_search.py`, `test_br03_save_resume.py`, `test_br02_page_numbers.py`
