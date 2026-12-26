# Kokoro TTS — Build Plan

## Status
- **Phase:** P0 manual test **partial (12-24)**: voices play, **but the chosen voice is NOT remembered after reload — bug reported 12-24, fix not yet planned**
- **Why reopened:** app ran on Python 3.14; kokoro 0.9.4 needs <3.13. Voice names were invalid, audio had no WAV header, and the tests never executed.
- **Prerequisites:**
  - [x] Python 3.12 installed
  - [x] User approved plan (2026-12-22)
  - [ ] Voice-save bug fixed and re-tested (reported 12-24)

## Build Plan
1. [x] Rewrite this plan.
2. [x] Create `book-reader\.venv312` (Python 3.12), add `kokoro==0.9.4` to `requirements.txt`, install, ignore `.venv312/`. Keep `.venv` as fallback.
3. [x] `tts.py`: voices `af_heart`, `am_adam`, `bf_emma`; 24 kHz 16-bit mono WAV; apply speed.
4. [x] Rewrite `test_au01_kokoro_voices.py` so tests execute and fail if Kokoro is missing.
5. [x] Run all suites.
6. [x] Update completed component MD, build sheet, status table, README.
7. [ ] **NEW (reported 12-24):** fix voice persistence — the chosen Kokoro voice is not remembered after reload. Investigate `PUT/GET /api/settings` save path + the reader's voiceSelect persist flow.

| File | Change |
|---|---|
| `book-reader\requirements.txt` | add kokoro |
| `book-reader\.gitignore`, `.dockerignore` | ignore `.venv312` |
| `book-reader\tts.py` | Kokoro backend |
| `book-reader\test_au01_kokoro_voices.py` | real tests |

## Test
| Test | Expected |
|---|---|
| Voices listed | three `kokoro-` voices |
| Synthesis per voice | playable WAV, not silent |
| Speed | slower setting gives longer audio |
| Unknown voice | `ValueError` |
| Piper | still produces WAV |
| `python run_tests.py` | all suites pass |

## Manual Testing Instructions
Prerequisite: `cd C:\Projects\Populate\book-reader`, then `.\.venv312\Scripts\uvicorn.exe app:app --port 7860`.
1. Open http://localhost:7860: the voice list shows the three Kokoro voices.
2. Play a chapter with each: clear speech.
3. Change speed: playback speed changes.
4. API: POST `/api/tts` with `{"text":"Hello","voice":"kokoro-af_heart","speed":1.0}` returns WAV.
5. Browser: reload, the chosen voice is remembered.
6. Comparison: a Piper voice still plays.

## User Capabilities
Read any book aloud with Kokoro or Piper voices, with speed control.
