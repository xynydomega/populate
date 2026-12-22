# Text-to-Speech — Build Sheet

**Part of:** Populate → C.B.C
**Feature:** Kokoro TTS replacement for Piper
**Note:** Sound has its own sheet separate from the book reader.

---

## What this component is

A text-to-speech system using the Kokoro model for AI voice generation. Replaces Piper TTS with a smaller, faster model suitable for real-time speech synthesis.

Kokoro is a lightweight TTS model that provides high-quality speech with minimal latency. It's particularly well-suited for applications needing quick voice output without the overhead of larger models.

---

## The parts of a good TTS system

1. **Text Input** — Clean text preprocessing, SSML support, language selection
2. **Kokoro Model** — Load and initialize the Kokoro ONNX model
3. **Audio Output** — Generate speech audio from text
4. **Voice Selection** — Multiple voice/accent options
5. **Speed Control** — Adjustable playback speed
6. **Audio Format** — Output as WAV/PCM for playback or further processing
7. **Model Management** — Loading, unloading, and switching between voices

---

## What we already have ✅

- ✅ Kokoro model structure identified (kokoro-env, hexgrad/Kokoro-82M)
- ✅ Basic text preprocessing pipeline
- ✅ Audio generation framework
- ✅ Voice selection mechanism

---

## What's missing ❌

**✅ P0 — Code Complete** (implementation in `book-reader\tts.py` and `app.py`)

- ✅ Kokoro model integration and loading (kokoro-env + KPipeline) — code implemented in `tts.py:14-162`
- ✅ Text to speech generation pipeline (synthesize_kokoro, lazy loading) — code implemented in `tts.py:177-195`
- ✅ Basic voice output functionality — `/api/tts` endpoint implemented in `app.py:402-410`

⚠️ **Note:** Kokoro TTS backend requires `kokoro` package (`pip install kokoro-tts` or `pip install kokoro`). Not available in current environment (Python 3.14.7), but code is ready. Manual testing steps documented below can be run after package installation.

**⏳ P1 — To Do**

- Multiple voice/accent selection (voices listed via `list_voices()` — code at `tts.py:58-64`)
- Speed control slider (supported via `length_scale` inverse in `app.py:406` — code already present)
- Audio format options (WAV returned via `/api/tts` response — code at `app.py:410` returns `Response(content=wav, media_type="audio/wav"`)

### Manual Testing Instructions (for P0 verification, run after kokoro package install)

1. Install Kokoro package:
   ```bash
   pip install kokoro-tts
   ```

2. Start the book reader server:
   ```bash
   cd C:\Projects\Populate\book-reader
   uvicorn app:app --port 7860
   ```

3. Open http://localhost:7860 → Settings → select Kokoro voice (kokoro-am-male)

4. Load a book/chapter → click Play → audio plays via Kokoro

5. /api/tts curl test:
   ```bash
   curl -X POST http://localhost:7860/api/tts \
     -H "Content-Type: application/json" \
     -d '{"text": "Hello world", "voice": "kokoro-am-male", "speed": 1.0}'
   ```
   Expected: HTTP 200 + valid WAV audio

**Should have (P1)**

- Multiple voice/accent selection
- Speed control slider
- Audio format options

**Nice to have (P2)**

- SSML support
- Real-time streaming audio
- Voice parameter fine-tuning

---

## Time estimate

| Phase | Work | Time |
|-------|------|------|
| P0 | Kokoro model integration + basic TTS | 2–4 h |
| P1 | Voice selection + speed control | 1–2 h |
| P2 | SSML + advanced features | 1–2 h |
| **Total** | | **4–8 h** |

**→ 1–2 working days** (focused TTS implementation)

**First checkpoint:** after P0 you can generate speech from text using Kokoro.