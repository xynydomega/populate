# B11 — Bookmarks + highlights (P2)

**Part of:** Book Reader build sheet → B11 (P2, needs B8)
**Date:** 2026-12-22
**Status:** ✅ done — `test_br17_bookmarks.py` passes

---

## Goal

Save bookmark/highlight positions per book and jump back to them from a mobile-first marks panel.

---

## API (all DB-backed — `marks` table from B8)

- `GET /api/books/{id}/marks` → `{bookmarks: [...], highlights: [...]}`
- `POST /api/books/{id}/marks` `{chapter, sentence, kind}` → create
  - bookmark dedupes on same position
- `DELETE /api/books/{id}/marks/{mark_id}`

---

## UI (mobile-first)

1. **Trigger** — toolbar 🔖 button → **Marks panel**
   - same overlay pattern as search; reading area only, sidebar stays
2. **Panel contents:**
   - "+ Bookmark here" (current position)
   - tappable list → jump to mark
   - "Highlight mode" toggle → when ON, tapping a sentence in the reading area toggles its highlight (`.hl` yellow via CSS var), doesn't play; tap again removes
3. **Highlights** render on chapter open from stored marks
4. No hover states — tap only

---

## Tests (`test_br17_bookmarks.py`)

- marks CRUD + dedupe + jump data
- Ends with `ALL B11 TESTS PASSED`

---

## Order

1. Plan sheet + build sheet tick
2. API endpoints (GET/POST/DELETE)
3. Marks panel + highlight mode + render on open
4. Tests → run test_b11 + full regression
5. C.C log
