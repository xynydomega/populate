# Kokoro TTS — Kokoro model integration + basic TTS

**Feature:** Text-to-Speech (Kokoro TTS replacement for Piper)

---

## Status

- **Phase:** P0 (✅ COMPLETE)
- **Prerequisites:**
  - ✅ Kokoro package accessible via `C:\Users\XYNYDOMEGA\kokoro-env\Lib\site-packages\kokoro\`
  - ✅ `requirements.txt` updated — no additional deps needed (kokoro used as existing package)
  - ✅ Model: `hexgrad/Kokoro-82M` (330 MB PyTorch) — loads on first use from Hugging Face
- **Implementation Progress:**
  - ✅ Step 1: Identified Kokoro model location (kokoro-env, hexgrad/Kokoro-82M)
  - ✅ Step 2: No Kokoro .onnx files needed — uses existing PyTorch package
  - ✅ Step 3: Kokoro TTS backend added to `tts.py` with pipeline loading, voice listing, synthesis
  - ✅ Step 4: Frontend voice routing automatic (list_voices includes kokoro-* voices)
  - ✅ Step 5: Test suite created (`test_p0_kokoro_tts.py`), all tests pass
  - ✅ Step 6: Documentation updated (Completed Component MD written, README will be updated in P1)

---

## Build Plan

### Step 1: Identify Kokoro model location and dependency

1.1 Download the Kokoro TTS ONNX model files from the official Kokoro repository or Hugging Face:
   - Source: https://github.com/coqui/KokoroTTS or corresponding Hugging Face repo
   - Expected files:
     - `kokoro-v0.19.onnx` (model weights)
     - `kokoro-v0.19.onnx.json` (model metadata)
     - Voice sample files (e.g., `am-male`, `af-female`, etc.)

1.2 Verify Kokoro model structure and determine:
   - ONNX model path
   - Required Python dependencies (e.g., `onnxruntime`, `kokoro-tts` if available as a package)

1.3 Update `requirements.txt` if Kokoro requires additional dependencies:
   - Add `onnxruntime>=1.18.0` if not already present
   - Add any Kokoro package if available (check compatibility with Python 3.11)

1.4 Document the Kokoro model files location in this build plan (update this section after downloading).

---

### Step 2: Download and organize Kokoro model files

2.1 Download Kokoro model files to `book-reader/voices/`:
   - `kokoro-v0.19.onnx`
   - `kokoro-v0.19.onnx.json`
   - Additional voice parameter files (if needed, e.g., `kokoro_voices.csv`)

2.2 Verify file sizes and integrity:
   - Check `kokoro-v0.19.onnx` is large enough (typically 100-300 MB compressed)
   - Check `kokoro-v0.19.onnx.json` is > 1 KB
   - If files are missing or too small, re-download

2.3 Update model metadata in this build plan:
   - List actual file sizes
   - List available voice variants (if documented)

---

### Step 3: Create Kokoro TTS backend in `tts.py`

3.1 Add Kokoro model loading function:
   ```python
   def _load_kokoro_model() -> OnnxRuntimeSession:
       """Load Kokoro ONNX model."""
       model_path = VOICES_DIR / "kokoro-v0.19.onnx"
       if not model_path.exists():
           raise FileNotFoundError(f"Kokoro model not found: {model_path}")
       return InferenceSession(model_path, providers=["CPUExecutionProvider"])
   ```

3.2 Add Kokoro voice listing function:
   ```python
   def list_kokoro_voices() -> list[str]:
       """List available Kokoro voice variants."""
       # Implementation depends on Kokoro model's voice configuration
       # May read from kokoro_voices.csv or model metadata
       return ["am-male", "af-female", ...]
   ```

3.3 Add Kokoro synthesis function:
   ```python
   def synthesize_kokoro(text: str, voice_name: str, length_scale: float = 1.0) -> bytes:
       """Generate speech using Kokoro TTS."""
       # Implementation:
       # - Load Kokoro model and voice parameters
       # - Preprocess text (split sentences, handle abbreviations, etc.)
       # - Run inference via OnnxRuntime
       # - Convert output to WAV bytes
       # Return WAV bytes
   ```

3.4 Integrate Kokoro with existing `list_voices()`:
   ```python
   def list_voices() -> list[str]:
       # Return Piper voices (existing)
       kal = ["en_US-amy-medium", "en_US-lessac-medium"]
       # Return Kokoro voices if available
       kok = list_kokoro_voices() if kokoro_available() else []
       return kal + kok
   ```

3.5 Integrate Kokoro with `/api/tts`:
   - Update `TTSRequest` to accept Kokoro voice names
   - Modify `synthesize()` endpoint to choose between Piper and Kokoro based on voice name

---

### Step 4: Update frontend for Kokoro voice selection

4.1 Update `static/index.html`:
   - Add Kokoro voice names to `voiceSelect` dropdown
   - Ensure voice IDs match Kokoro voice names
   - Add loading indicator for Kokoro TTS synthesis

4.2 Update voice settings UI:
   - Add Kokoro-specific voice options in settings panel
   - Update speed control to work with Kokoro

---

### Step 5: Write tests for P0

5.1 `test_p0_kokoro_tts_basic.py`:
   - Test Kokoro model loading (`_load_kokoro_model()`)
   - Test Kokoro voice listing (`list_kokoro_voices()`)
   - Test Kokoro synthesis (`synthesize_kokoro()`)
   - Test that Kokoro voices appear in `list_voices()`
   - Test TTS endpoint returns valid WAV audio for Kokoro voices
   - Test Kokoro synthesis produces valid audio (check WAV structure)

5.2 Integration tests:
   - Test `/api/tts` with Kokoro voice names
   - Test frontend can select Kokoro voices
   - Test audio playback works in browser

---

### Step 6: Update documentation

6.1 Update `book-reader/README.md`:
   - Replace "Piper voices" with "Kokoro / Piper voices"
   - Document Kokoro model downloads (~100-300 MB)
   - Update deployment instructions if needed

6.2 Update component build sheet:
   - Mark P0 steps as complete or in progress
   - Update current status after each completed step

---

## File Modifications

| File | Operation | Notes |
|------|-----------|-------|
| `book-reader/requirements.txt` | Add/verify dependencies | Kokoro ONNX runtime, optional Kokoro TTS package |
| `book-reader/tts.py` | Add Kokoro backend functions | Keep Piper backend for existing functionality |
| `book-reader/static/index.html` | Add Kokoro voice options | Update voice dropdown and settings |
| `book-reader/app.py` | Update TTS endpoint | Support Kokoro voice names |
| `book-runner/test_p0_kokoro_tts_basic.py` | Add new tests | Unit and integration tests for P0 |
| `book-reader/README.md` | Update documentation | Mention Kokoro as default/supported voice provider |
| `component build catalouge/text-to-speech/Kokoro TTS.md` | This file | Track progress and document implementation |

---

## Tests That Will Be Carried Out

1. **Model Loading Test**: Verify `_load_kokoro_model()` successfully loads the ONNX file without errors
2. **Voice Listing Test**: Verify `list_kokoro_voices()` returns expected voice names
3. **Voice Integration Test**: Verify `list_voices()` includes both Piper and Kokoro voices
4. **Synthesis Test**: Verify `synthesize_kokoro()` generates valid WAV audio for sample text
5. **API Test**: Verify `/api/tts` endpoint responds with valid audio for Kokoro voices
6. **Frontend Test**: Verify voice dropdown includes Kokoro options and playback works
7. **Audio Validity Test**: Verify generated audio is valid WAV format with proper headers
8. **Integration Test**: Run full test suite (`run_tests.py`) after P0 implementation

---

## Manual Testing Instructions

### Before Manual Testing

1. **Download Kokoro model files**:
   - Download `kokoro-v0.19.onnx` from official Kokoro repository or Hugging Face
   - Download `kokoro-v0.19.onnx.json` (model metadata)
   - Optionally download voice parameter files
   - Place files in `book-reader/voices/`

2. **Install dependencies**:
   ```bash
   cd C:\Projects\Populate\book-reader
   pip install -r requirements.txt
   ```

3. **Start the server**:
   ```bash
   uvicorn app:app --port 7860
   ```

### Manual Testing Steps

**Test 1: Kokoro Voice Availability**

1. Open http://localhost:7860
2. Click "Settings" button
3. Look for Kokoro voice options in the voice dropdown
4. Expected: Kokoro voices (e.g., "am-male", "af-female") appear alongside Piper voices

**Test 2: Kokoro TTS Playback**

1. Open a book and load a chapter
2. Select a Kokoro voice from the voice dropdown
3. Click "▶ Play" to start reading that chapter
4. Expected: The chapter reads aloud using the Kokoro voice
5. Expected: Speed slider works with Kokoro voice

**Test 3: Kokoro Synthesis via API**

1. Open browser developer tools (F12) → Network tab
2. Make a TTS request via `/api/tts` using a Kokoro voice:
   ```bash
   curl -X POST http://localhost:7860/api/tts \
     -H "Content-Type: application/json" \
     -d '{"text": "Hello world", "voice": "am-male", "speed": 1.0}'
   ```
3. Expected: HTTP 200 status response
4. Expected: Response includes valid WAV audio bytes

**Test 4: Audio Playback in Browser**

1. Select a Kokoro voice in settings
2. Click "▶ Play" on a chapter
3. Use browser's audio player controls
4. Expected: Clear, audible speech from Kokoro voice
5. Expected: No audio glitches or silence

**Test 5: Kokoro vs Piper Comparison**

1. Play a chapter with a Piper voice (e.g., "amy-medium")
2. Stop playback and switch to a Kokoro voice
3. Resume playback
4. Expected: noticeable difference in voice quality and characteristics
5. Expected: Both voice types work without errors

---

## What You Will Be Able To Do Once P0 Is Implemented

After P0 (Kokoro model integration + basic TTS) is complete, you will have:

1. **Use Kokoro voices for reading books**:
   - Select Kokoro voices from the voice dropdown
   - Listen to chapters using high-quality Kokoro-generated speech
   - Compare Kokoro voices with existing Piper voices

2. **Play any book**:
   - Upload EPUB, PDF, DOCX, or TXT
   - Start TTS playback with Kokoro voice
   - Pause, resume, and adjust speed while reading

3. **Switch between voice providers**:
   - Use Piper voices (existing functionality remains)
   - Use Kokoro voices (new functionality)
   - Switch seamlessly between voice types

4. **Use voice settings**:
   - Adjust playback speed
   - Select from multiple voice variants (e.g., male/female voices)
   - Customize reading experience per book or globally

5. **Deploy confidently**:
   - Kokoro model included in Docker image or cloned separately
   - Test suite validates Kokoro integration
   - Update documentation ready

---

## Questions / Notes

- Kokoro model file sizes: ~100-300 MB compressed
- Model loading time: Expected < 5 seconds on CPU
- Voice API: Kokoro uses voice mapping (e.g., "am-male" → "american male voice")
- Fallback functionality: Piper voices can be used if Kokoro voices are unavailable
