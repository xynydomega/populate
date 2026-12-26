# Save progress + resume — B2

**Feature:** Book Reader · **Part of:** C.B.C → `Book reader`
**Status:** ✅ done — tests passed (`test_br03_save_resume.py` + `test_br02_page_numbers.py` regression)
**Estimate:** 3–4 h

---

## What it is

The "Resume where you stopped" P0. The reader remembers, per book, exactly which chapter + sentence you were on — even after closing the browser or restarting the server.

## What it does

- **Saves** your position automatically as you read/listen (chapter index + sentence index)
- **Asks first** on reopen: "Resume where you left off?" with **Resume** / **Start over** buttons
- Shows in the library which books are in progress (and how far)

**UX decision (chosen):** Ask first — never resume silently.

---

## Steps

| # | Step | Where |
|---|------|-------|
| 1 | **Storage** — small `progress.json` per book (`{chapter, sentence, updated}`), separate from `book.json` so saves stay tiny; load/save helpers | `app.py` |
| 2 | **API** — `PUT /api/books/{id}/progress` (save, server clamps bad values); progress included in book GET/summary; lives in book folder so delete cleans it up | `app.py` |
| 3 | **Auto-save** — save on every position change (chapter open, sentence click, playback advance), debounced ~400 ms | `index.html` |
| 4 | **Resume prompt** — reopening a book with saved progress (position > start) shows the Resume / Start over modal; no progress → opens at start silently; invalid saved chapter → treated as no progress. "Start over" writes {0,0} so the prompt stays away | `index.html` |
| 5 | **Library hint** — books with progress show `— Ch. 3 · 42%` in the book selector (percent from per-sentence counts) | `index.html` |
| 6 | **Tests + docs** — `test_br03_save_resume.py`: save→fetch roundtrip, out-of-range handling, no-progress fallback, delete cleanup; tick B2 in build sheet + `docs\1-book-reader\BR03-save-resume_done.md` | tests + C.C |

---

## Outcome when successful

1. Read to **Chapter 3, sentence 12**, close the tab → reopen the book → prompt appears → click **Resume** → exactly sentence 12, highlighted, progress bar correct
2. Position survives **server restart** (on disk, not in the browser)
3. **Start over** → back at the beginning, prompt doesn't reappear until you stop somewhere new
4. Books uploaded before B2 start at the beginning — no errors
5. Deleting a book removes its progress with it
6. `test_br03_save_resume.py` → all green; build sheet + C.C updated
