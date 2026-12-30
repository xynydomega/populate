# BR21 Paste Text — Build Plan

## Status
- **2026-12-28 12:19:** written, awaiting approval. Nothing built.
- **Approved 2026-12-28 12:21.** Building phase 1.
- **2026-12-28 12:30: built.** All 3 steps done. `test_br21_paste_text.py` PASS · full runner green up to the pre-existing AI17 failure (its fix plan separately awaiting approval) · AI18/BR20/BR21 re-run PASS after it. Record: `BR21-paste-text_done.md`.
- **2026-12-28 14:46:** Play bug root-caused (see Fix phase). Double-click theory superseded — user plays once. Fix plan v2 written, awaiting approval. Nothing built.
- **Approved 2026-12-28 14:58. 15:05: fix built.** All 5 steps done. `test_br21_web_audio.py` PASS · browser E2E (default autoplay policy, trusted click): all 4 sentences to natural end, pause/resume OK, no toast · full runner green to pre-existing AI17 · AI18/BR20/BR21×2 re-run PASS.

## Goal
Paste any copied text into the reader and hear it read aloud — no file needed.

## How (why there are no server changes)
The reader already reads a `.txt` upload aloud: `POST /api/books` accepts `.txt`, `parsers._parse_txt` splits it into chapters (md headings → chapters, else chunks), `_split_chapter_sentences` makes `sentences[]`, and the play bar speaks one sentence at a time via `/api/tts`.
So the browser can wrap the pasted text into a `File` named `<title>.txt` and reuse the **existing** upload → poll → open flow untouched.

## Build Plan

| # | Step | Files |
|---|---|---|
| 1 | **UI:** "Paste text" button beside Upload (library/empty state too). Opens a panel with a Title box (default "Pasted text"), a textarea, and an **Add to library** button. JS builds `new File([text], title + ".txt")` and feeds it through the existing upload/poll/open code; closes the panel on success, shows the usual parse progress. | `book-reader\static\index.html` |
| 2 | **Test:** (a) API proof: `TestClient` POSTs a `.txt` file through `/api/books` → status `ready` → chapter `sentences` non-empty → `DELETE` cleanup; (b) UI proof (BR18 style): read `index.html` as text, assert the paste button, textarea, and wiring ids exist. Register in the runner. | `book-reader\test_br21_paste_text.py` (new), `book-reader\run_tests.py` |
| 3 | **Docs:** this plan's status, `BR21-paste-text_done.md`, `BR21-paste-text_roadmap.md` (new, required by AGENTS §3), `CBC PEDIGREE.md`, `CHANGELOG.md`. | docs |

## Test
`python test_br21_paste_text.py`, then full `python run_tests.py` — all suites pass.

## Manual Testing
Click **Paste text** → paste a paragraph → **Add to library** → book opens → press play → hear it; tap a sentence to start there; reload, resume still works.

## User Capabilities
Anything copied (article, notes, email) can be listened to without saving a file first.

## Fix phase — browser blocks `play()` outside a click *(added 2026-12-28 14:46 · Approved 14:58 · built 15:05)*

**Diagnosis (confirmed 2026-12-28 14:46):** Single click Play → toast **"Playback failed: The play method is not allowed by the user agent or the platform in the current context, possibly because the user denied permission."** (`NotAllowedError` from `audio.play()`), then silent stop. Progress data shows sentence 0 completing (saved `sentence 1`) — playback starts, then dies.

Cause: the code calls `audio.play()` **after** `await fetchSentence(...)` (index.html:753→759) and again from the `ended` event (index.html:783→788) — both are **outside your click**. Your browser's autoplay policy demands a fresh user gesture for every `play()`, so it rejects the second-and-later sentences (and sometimes the first). Server, TTS, and book data are all green; the double-click theory is dead — you play once.

**Fix: switch playback to the Web Audio API** — an `AudioContext` resumed **inside your click** plays every sentence afterwards without needing another gesture (standard pattern; works under all autoplay policies).

| # | Step | Files |
|---|---|---|
| 1 | Create `AudioContext` lazily on first Play click; `resume()` it inside the click handler (the one gesture we get). | `book-reader\static\index.html` |
| 2 | Cache raw `ArrayBuffer`s instead of object URLs; `decodeAudioData` per sentence; play via `createBufferSource().start()`. Advance on `source.onended` (same sentIdx++ / saveProgress flow as today). Keep the post-await `if (!state.playing) return;` guard so Stop during a fetch never starts audio. | `book-reader\static\index.html` |
| 3 | Pause = `ctx.suspend()` (position kept), resume = `ctx.resume()` from the Play click, Stop = `source.stop()`. Sentence-tap while playing stops the old source (no `onended` advance) and starts the new one. Drop all JS use of the `<audio>` element. | `book-reader\static\index.html` |
| 4 | **Test:** new `book-reader\test_br21_web_audio.py` — static source asserts (BR18 style): `AudioContext`, `decodeAudioData`, `createBufferSource`, `onended`, no `audio.play()` left; register in `run_tests.py`. | `book-reader\test_br21_web_audio.py` (new), `book-reader\run_tests.py` |
| 5 | **Docs:** this status line, `BR21-paste-text_done.md`, roadmap phase tick, `CBC PEDIGREE.md`, `CHANGELOG.md`. | docs |

**Test:** `python test_br21_web_audio.py` + full `python run_tests.py`.
**Manual Testing:** click Play once → sentence after sentence keeps flowing (no stop, no toast); Pause mid-sentence → Resume continues from the same spot; Stop works; tap another sentence while playing → jumps there and keeps playing.
**User Capabilities:** playback no longer depends on your browser's autoplay rules — one click plays the whole book.

## Later (not in this build)
Send pasted text straight to AI cleanup · save a paste as a memory note · voice/speed controls are BR09 and already exist.
