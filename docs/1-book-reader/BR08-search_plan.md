# B3 — Search

**Part of:** Populate → Book Reader → C.B.C
**Build sheet:** `BOOK-READER.md`
**Mobile-first:** yes — search panel covers reading area only (sidebar stays visible)

---

## Goal

Find a word/phrase anywhere in the open book and jump straight to it.

---

## API

`GET /api/books/{book_id}/search?q=...&limit=50`

- Case-insensitive substring scan over every chapter's `sentences[]`
- 404 if book missing, 400 if `q` missing or shorter than 2 chars
- Response:
```json
{
  "query": "temperature",
  "total": 23,
  "matches": [
    {"chapter": 7, "sentence": 5, "title": "2.0 OBJECTIVES",
     "snippet": "…concept of <mark>temperature</mark>…", "page": 19}
  ]
}
```
- `snippet`: ±60 chars around first hit, match wrapped in `<mark>`
- `page`: `sentence_pages[j]` when present, else `chapter.page_start`
- `total` = full count; `matches` capped at `limit` (default 50)

---

## UI (mobile-first)

1. **Trigger** — 🔍 button in `.toolbar`, 44×44 tap target, visible only when book open
2. **Panel** — overlays **reading area only** (`.content` / `.stage`), sidebar untouched
   - Large input (16px font, no iOS zoom), auto-focused, ✕ close button
   - Debounced 400 ms live search while typing
3. **Results** — full-width tappable rows, min 56px:
   - title line, snippet with `<mark>`, page badge
   - empty state: `No matches for "…"`
4. **Jump** — tap row → close panel → `openChapter(ch, sent)` → `.para.match` highlight (accent bg) for 2 s
5. No hover states anywhere — tap only

---

## Tests (`test_br08_search.py`)

- Upload TXT fixture → search known word → assert shape, indices in range
- Case-insensitive match
- Missing book → 404
- Empty / 1-char query → 400
- `limit` respected
- Ends with `ALL B3 TESTS PASSED`

---

## Order

1. Plan sheet + build sheet tick
2. API endpoint
3. UI panel + jump + highlight
4. Tests → run test_pages, test_progress, test_search
5. C.C log
