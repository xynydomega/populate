# B2 — Save progress + resume ✅

**Feature:** Book Reader
**Completed:** 2026-12-21

## What was done
- **Storage:** `progress.json` per book (`{chapter, sentence, updated}`) — separate from `book.json` so saves stay tiny; corrupt/missing file = treated as no progress
- **API:** `PUT /api/books/{id}/progress` (server validates chapter range, clamps oversized sentence); progress included in book GET/summary; lives inside the book folder so delete cleans it up
- **Auto-save:** position saved on chapter open, sentence click, playback advance, stop — debounced 400 ms
- **Resume prompt (ask first):** reopening a book with saved progress shows "Resume where you left off? Chapter X — sentence Y" with **Resume** / **Start over** buttons; no progress → opens at start silently; invalid saved chapter → treated as no progress; **Start over** writes {0,0} so the prompt stays away
- **Library hint:** books with progress show `— Ch. 3 · 42%` in the book selector (percent from per-sentence counts, now included in summary)

## Code
- `book-reader\app.py` — `_load_progress`, `ProgressRequest`, PUT endpoint, `progress` + `sentences` count in summary
- `book-reader\static\index.html` — resume modal, `saveProgress()` debounce, `openChapter(idx, sentIdx)` with clamping, `progressHint()`

## Verified
`book-reader\test_br03_save_resume.py` → **ALL B2 TESTS PASSED**
- save → roundtrip via GET single + GET list
- out-of-range chapter → 400; oversized sentence → clamped to last
- start over → {0,0}
- progress file inside book folder → delete removes it
- book without progress → null, no errors
- regression: `test_br02_page_numbers.py` → ALL B1 TESTS PASSED

**Plan sheet:** `..\..\docs\1-book-reader\BR03-save-resume_plan.md`

**Next component:** B3 — Search
