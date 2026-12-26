# B8 — SQLite storage (P1)

**Part of:** Book Reader build sheet → B8 (P1 foundation)
**Date:** 2026-12-22
**Status:** ✅ done — `test_br14_database.py` passes

---

## Goal

Replace per-book JSON files with a single queryable `books.db`.

---

## Schema

```sql
books(id TEXT PK, title, format, uploaded REAL, pages INT, data TEXT)   -- data = full book JSON
progress(book_id TEXT PK, chapter INT, sentence INT, updated REAL)
settings(key TEXT PK, value TEXT)                                        -- single row 'prefs'
marks(id INTEGER PK AUTOINC, book_id, chapter INT, sentence INT, kind TEXT, created REAL)
  -- kind: 'bookmark' | 'highlight'  (B11)
```

## Design decisions

- Chapters stay a JSON blob (`data`) — dozens of books, not millions; avoids risky normalization; search/TTS unchanged
- **Original uploaded files stay on disk** (`original.{ext}`) — enables OCR (B10) re-parse later; DB is source of truth for reading
- **Migration on startup:** glob `books/*/book.json` → import to DB (book + progress) → remove the two JSON files, keep `original.*`
- `_load_book/_save_book/_load_progress/list/delete/save_progress` + settings GET/PUT → DB-backed, API shapes unchanged
- Frontend: **no changes** (same endpoints)

---

## Tests (`test_br14_database.py`)

- Migration from legacy dirs
- save/load/progress roundtrip
- delete removes DB rows
- settings in DB
- marks table exists
- Ends with `ALL B8 TESTS PASSED`

---

## Order

1. Plan sheet + build sheet tick
2. db module + migration
3. Wire API handlers
4. Tests → run test_b8 + full regression
5. C.C log
