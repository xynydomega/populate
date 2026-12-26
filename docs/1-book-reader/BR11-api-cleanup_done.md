# B6 — API cleanup ✅

**Feature:** Book Reader
**Completed:** 2026-12-22

## What was done
- **Removed dead endpoint** — `GET /api/search` (global cross-book search) deleted; frontend only ever uses per-book `GET /api/books/{id}/search`, no test referenced the old route
- **Fixed 500 → 404** — `DELETE /api/books/{id}` on a nonexistent book now raises `HTTPException(404)` instead of crashing on `FileNotFoundError`; also clears any stale parse-status entry
- **Removed dead frontend code** — old `themeSelect`/`fontSizeSelect` handlers (localStorage-only, no server sync) were being overwritten by the B4 `persistSettings()` handlers; deleted the dead block
- **Audited, no change needed** — all other 14 routes are used by the frontend; request models validate (`ProgressRequest` ge=0, `TTSRequest` bounds); every failure path returns `{"detail": ...}` which `api()` already reads; progress GET is embedded in book `_summary` (frontend only PUTs)

## Code
- `book-reader\app.py` — removed `search_books` + route; guarded `delete_book` (+ `_PARSE_STATUS.pop`)
- `book-reader\static\index.html` — removed dead settings handler block (16 lines)

## Verified
- `test_br11_api_cleanup.py` — old search 404, delete-missing 404, upload→list→delete→gone→404, per-book search still works, endpoint smoke (status/settings/chapter/progress), error shape `{"detail"}` → **ALL B6 TESTS PASSED**
- `test_br10_drag_drop.py` → **ALL B5 TESTS PASSED**
- `test_br09_settings.py` → **ALL B4 TESTS PASSED**
- `test_br08_search.py` → **ALL B3 TESTS PASSED**
- `test_br03_save_resume.py` → **ALL B2 TESTS PASSED**
- `test_br02_page_numbers.py` → **ALL B1 TESTS PASSED**
- JS balance 0; single definitions of `applySettings`/`persistSettings`/`themeSelect.onchange`

## Plan sheet:
`..\..\docs\1-book-reader\BR11-api-cleanup_plan.md`

**Next component:** B7 — Tests + deploy (final)
