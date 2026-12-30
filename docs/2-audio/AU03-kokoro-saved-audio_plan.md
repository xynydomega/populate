# AU03 Kokoro Saved Audio — Build Plan

**Date:** 2026-12-28 15:05  
**Feature:** Book Reader (AU — Audio)  
**Status:** ✅ Built — 2026-12-28 15:50  
**Build Plan (steps and files):**  

1. **`book-reader/audio_jobs.py`** — Added `list_saved_audio(book_id)` method that scans `audio/<book_id>/*/` for `.mp3` files and returns `{chapter, part, voice, size_bytes, url}` per saved part.
2. **`book-reader/audio_jobs.py`** — Added `GET /api/books/{book_id}/audio/saved` endpoint returning the saved-audio list (inside `register`, before `return jobs`).
3. **`book-reader/static/index.html`** — Added "Kokoro Audio" button in the toolbar; a `kokoroPanel` listing saved parts (chapter, part, voice, size) with a Play button per row hitting the existing `.mp3` endpoint via Web Audio.
4. **`book-reader/test_au03_kokoro_saved_audio.py`** — New unit test: generate a saved part, verify it appears in the saved list, verify play URL returns MP3.
5. **`book-reader/run_tests.py`** — Registered `test_au03_kokoro_saved_audio.py` in the SUITES list.

**Test:** `python run_tests.py` — ALL 37 SUITES PASSED 2026-12-28 15:50 (including new AU03 test).

**Manual Testing Instructions:**
1. Start the server from `.venv312`.
2. Open a book, request Kokoro audio for a part (wait until ready).
3. Click the new "Kokoro Audio" button → panel lists the saved part.
4. Click Play on a row → audio plays from the saved MP3.

**User Capabilities:** See and play all saved Kokoro audio for a book, part by part.

---

Approval: Approved 2026-12-28 15:05
