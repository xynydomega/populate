# Local LLM L2 — Map Chat with Voice

**Status:** built 12-24, tests passed 12-24 (18/18). Tuned 12-24: prompt hardened (under 60 words, plain text, never cut mid-sentence), `max_tokens` 300 — fixes the truncated-reply manual test. **Manual test passed 12-24: "works just fine for now" — updates requested later.**

## Summary
Typing in the Mental Map's chat pill now gets a **local Qwen reply** (`POST /api/map/chat`, map-assistant system prompt, max 220 tokens). The reply appears in a **small box above the pill — ~25 words visible**, full text scrollable, and **nothing shows until the reply is ready** (generation hidden). Your TTS voices (Kokoro/Paradee/piper, reader's saved voice + speed, fallback `paradee-heart`) **read it aloud sentence by sentence** while the box **auto-scrolls to the sentence being read**; manual scrolling always works and the next sentence re-aligns. Sending again stops current playback (token-guarded).

## Tests
New `test_ai02_map_chat.py`: chat endpoint ok (mocked model), empty → 400, model down → 503, map page contains reply box + rSent wiring. `test_mm01_map.py` extended with the reply-box element test. Registered in `run_tests.py`. **18/18 passed (12-24).**

## Files
- `cleanup.py` (`chat()` — map assistant prompt, temp 0.3, max_tokens 220)
- `app.py` (`ChatRequest`, `POST /api/map/chat` with 400/503/502)
- `static\map.html` (`#chatReply` box above pill, sentence spans, voice loop mirroring the reader's TTS pattern, wheel/touch guards so the map zoom doesn't hijack box scrolling, `isUiTarget` includes the box)
- `test_ai02_map_chat.py` (new), `test_mm01_map.py` (box test), `run_tests.py` (+1 suite)

## What you can do
On the map: type a question → wait a beat → the box shows the answer (25 words at a time) and your voice reads it while the text scrolls; drag/scroll the box yourself whenever you like.

## Known limits
First reply takes a few seconds (chat + first TTS synth before audio). If the browser blocks autoplay, click the page once and resend. Model must be running (`run-llama.bat` / `run`) or the box shows the not-running message. Organise menu item is still a placeholder.
