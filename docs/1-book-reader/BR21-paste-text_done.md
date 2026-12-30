# BR21 Paste Text — Completed Record

**Built:** 2026-12-28 12:21–12:30 (approved 12:21) · Plan: `BR21-paste-text_plan.md`
**Play fix built:** 2026-12-28 14:58–15:05 (approved 14:58) — see Fix below

## Summary
The reader accepts copy-pasted text: a **Paste text** button (header + empty state) opens a box with a Title field and a textarea. **Add to library** wraps the text into a `<title>.txt` `File` in the browser and reuses the existing upload → poll → open flow untouched — no server changes. The pasted book reads aloud with the existing play bar, sentence tap, resume and search, exactly like an uploaded `.txt`.

## Tests and results
- `test_br21_paste_text.py` **PASSED** 2026-12-28 12:29 — (a) API: `.txt` upload (`Pasted text.txt`, text/plain) → title `Pasted text`, chapter sentences include every pasted line, search hits, empty upload rejected, `DELETE` cleanup; (b) UI: all six element ids present, ≥3 `.paste-open` buttons, `new File([text]` → `uploadFile(file)` wiring.
- Full `run_tests.py` 2026-12-28 12:28: every suite green until the **pre-existing AI17 failure** (old-API test vs rewritten `groq_interpreter`; fix plan awaiting separate approval — not caused by BR21). Suites after it re-run individually: AI18 PASS · BR20 PASS · BR21 PASS.
- One fix during build: test compared `"Viscosity"` case-sensitively → lowercased the join.

## Files changed
- `book-reader\static\index.html` — `#pasteBtn` (header), paste button in `#emptyState` and in the upload-error reset string, `#pasteModal` (title + textarea + Add/Cancel), JS: `.paste-open` delegation → `openPaste()`, `pasteAddBtn` builds the `.txt` `File` (title sanitized, `.txt` suffix stripped) and calls the existing `uploadFile`.
- `book-reader\test_br21_paste_text.py` (new) · `book-reader\run_tests.py` (suite registered).
- Docs: this record, plan status, `BR21-paste-text_roadmap.md` (phase 1 ticked), `CBC PEDIGREE.md`, `CHANGELOG.md`.

## What you can do
Click **Paste text** → paste anything → **Add to library** → press play and hear it; tap a sentence to start there; reload and resume still work.

## Known limits
- Pasted text is split into chapters only if it contains markdown-style headings; otherwise one "Part" chunk (same as any `.txt`).
- The panel closes when you press Add; parse progress shows in the usual toast/empty state. If parsing fails, re-paste (the box starts empty).
- Manual test 🧪 still yours: paste a real passage and listen.

## Fix — playback stopped after sentence 1 (2026-12-28 15:05)
**Symptom:** one click Play → audio starts → stops with a fading "Playback failed: The play method is not allowed…" toast. **Cause:** the code called `audio.play()` after an `await` (and from the `ended` event) — outside your click; your browser's autoplay policy rejected it. Server/TTS/book data were all green; the earlier double-click theory was wrong.

**Fix:** playback moved to the **Web Audio API** — the `AudioContext` is unlocked by your Play click, then every following sentence plays without needing another gesture. Pause = `ctx.suspend()` (keeps the exact spot), resume = `ctx.resume()` in the Play click, stop/tap = `source.stop()`. Sentence advance moved from the `<audio>` `ended` event to `source.onended`. Caching now stores raw `ArrayBuffer`s.

**Tests:** `test_br21_web_audio.py` **PASS** (static: Web Audio path present, old `audio.play()` gone, post-fetch guards) · browser E2E under **default autoplay policy with a trusted click**: all 4 sentences to natural end, pause → `suspended` → resume → `running` mid-sentence, zero toasts · full runner green to pre-existing AI17 · AI18/BR20/BR21×2 re-run PASS. `node --check` on the page script OK.

**Files:** `book-reader\static\index.html` (fetchSentence ArrayBuffer cache, getAudioCtx/stopSource/onSentenceEnded, playCurrent rewrite, playBtn suspend/resume, sentence-tap stopSource, `<audio>` element removed), `book-reader\test_br21_web_audio.py` (new), `book-reader\run_tests.py`.

**Your manual test 🧪:** click Play once → sentence after sentence keeps flowing, no toast; Pause mid-sentence → Resume continues from the same word; Stop and sentence-tap still work.
