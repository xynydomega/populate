# B12 — Phone bottom-bar (P2)

**Part of:** Book Reader build sheet → B12 (P2 final)
**Date:** 2026-12-22

## Status

- **Phase:** P2 (final Book Reader component)
- **Prerequisites:**
  - [x] B8–B11 complete (SQLite, HTML, OCR, bookmarks/highlights)
  - [x] User approved plan (2026-12-23)
- **Progress:**
  - [x] 1. Plan sheet completed with all mandatory sections
  - [x] 2. CSS media query + bar markup (wire existing handlers)
  - [x] 3. Hide duplicate toolbar controls on mobile
  - [x] 4. Tests (`test_b12.py`) + full regression (`run_tests.py`) — ALL 15 SUITES PASSED (2026-12-23)
  - [x] 5. C.C log (B12.md + build sheet tick + README + FEATURE-COMPLETED.md)
- **Status:** complete (automated tests green; manual phone-width check pending with user)

## Goal

Mobile reading controls in a fixed bottom bar; desktop unchanged.

---

## Build Plan

1. **Complete this plan sheet** — add the mandatory sections (Status, Build Plan, Test, Manual Testing, User Capabilities).
   - File: `component build catalouge\Book reader\Phone bottom-bar B12.md` (this file)
2. **CSS + markup in `book-reader\static\index.html`** (only code file touched):
   - Add `.bottom-bar` base rule: `display: none` (hidden on desktop).
   - In the existing `@media (max-width: 720px)` block:
     - `.bottom-bar`: `display: flex; position: fixed; bottom: 0; left: 0; right: 0;` panel background, top border, safe padding, z-index above content.
     - Hide toolbar duplicates: `.player #playBtn, .player #prevBtn, .player #nextBtn { display: none; }` (Stop stays).
     - `.stage { padding-bottom: 76px; }` so content clears the bar.
   - Add markup before `<div class="toast">`:
     ```html
     <div class="bottom-bar" id="bottomBar" hidden>
       <button id="bottomPrevBtn" class="btn secondary" disabled>‹</button>
       <button id="bottomPlayBtn" class="btn" disabled>Play</button>
       <button id="bottomNextBtn" class="btn secondary" disabled>›</button>
       <span id="bottomLabel">-</span>
     </div>
     ```
   - `hidden` attribute removed when a book opens (`openBook`), restored on delete — mirrors `#toolbar`.
3. **JS wiring — existing handlers only, no new playback logic** (same file):
   - `$("bottomPlayBtn").onclick = () => $("playBtn").click();` (same for prev/next → `#prevBtn`/`#nextBtn` clicks).
   - `syncBottomBar()`: mirrors `#playBtn` text (Play/Pause) into `#bottomPlayBtn`, writes `Ch. X/Y · Z%` into `#bottomLabel`, syncs `disabled` states with toolbar buttons.
   - Call `syncBottomBar()` at the end of `updateProgress()` and `stopPlayback()` (covers open, play, pause, sentence advance, stop).
4. **Tests** — `book-reader\test_b12.py` (JS/CSS balance check) + register in `run_tests.py`.
5. **Docs immediately after green tests** (Rule 4): tick this sheet, tick `BOOK-READER.md`, write `completed components\book reader\B12.md`, update `completed components\README.md`, write `FEATURE-COMPLETED.md` (B12 is last).

### File modifications table

| File | Change |
|---|---|
| `book-reader\.gitignore` | ignore `my populate project convo with chatgpt.md` (user request) |
| `book-reader\static\index.html` | `.bottom-bar` CSS + media-query rules, bar markup, `syncBottomBar()` + click wiring, open/delete show/hide |
| `book-reader\test_b12.py` | new — markup/media-query/JS-id balance checks |
| `book-reader\run_tests.py` | add `test_b12.py` to SUITES |
| `component build catalouge\Book reader\Phone bottom-bar B12.md` | this sheet (status + sections) |
| `component build catalouge\Book reader\BOOK-READER.md` | tick B12 |
| `component build catalouge\completed components\book reader\B12.md` | new C.C log |
| `component build catalouge\completed components\book reader\FEATURE-COMPLETED.md` | new — feature done |
| `component build catalouge\completed components\README.md` | status table |

---

## Test Section

| Test | What it validates | Expected |
|---|---|---|
| `test_b12.py` — markup present | bar div + 4 ids exist in `index.html` | pass |
| `test_b12.py` — media query | `@media (max-width: 720px)` contains `.bottom-bar { display: flex` (shown) and base rule has `display: none` (hidden desktop) | pass |
| `test_b12.py` — toolbar dupes hidden on mobile | media block hides `#playBtn/#prevBtn/#nextBtn` | pass |
| `test_b12.py` — stage padding | media block adds bottom padding to `.stage` | pass |
| `test_b12.py` — JS/CSS balance | every `$("id")` referenced in the script exists in the HTML | pass |
| `test_b12.py` — handler wiring | bottom buttons delegate to existing `playBtn/prevBtn/nextBtn` clicks | pass |
| `python run_tests.py` | full regression, all suites incl. new one | ALL SUITES PASSED |

---

## Manual Testing Instructions

**Prerequisites:** `cd C:\Projects\Populate\book-reader`, run `.\.venv312\Scripts\uvicorn.exe app:app --port 7860` (or `.venv`), open http://localhost:7860, load a book.

1. **Desktop (>720px):** no bottom bar; toolbar shows Play/Stop/‹/› as always.
2. **Squish window ≤720px:** fixed bottom bar appears with ‹ · Play · › + `Ch. X/Y · Z%`.
3. **Toolbar on phone:** Play/‹/› gone from top bar (Stop remains).
4. **Clearance:** scroll to end of a chapter — last line not hidden under the bar.
5. **Play from bar:** tap bar ▶ → audio plays, label flips to Pause; pause flips back.
6. **Nav from bar:** ‹/› change chapter, label updates; keyboard Space/←/→ still work.
7. **Sync:** play/pause via top (desktop resize mid-session) or sentence tap → bar label stays correct.
8. **No book loaded:** bar hidden; after delete → bar hidden again.

---

## User Capabilities

After B12, the user can:
- Read and control playback on a phone with one thumb: bottom-bar **‹ prev · ▶ play/pause · next ›** always reachable.
- See current **chapter + percent** at a glance while reading on mobile.
- Keep the clean desktop layout — bottom bar only appears on small screens.
- Finish the Book Reader feature: all components B0–B12 complete → FEATURE-COMPLETED.md.
