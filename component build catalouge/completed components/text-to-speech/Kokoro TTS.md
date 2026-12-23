# Kokoro TTS — Completed Component (P0)

**Status:** automated tests pass (2026-12-23); manual listening test pending.
**Build plan:** `component build catalouge\text-to-speech\Kokoro TTS.md`

## What it does
Voices `kokoro-af_heart`, `kokoro-am_adam`, `kokoro-bf_emma` sit beside the Piper voices. Output is 24 kHz 16-bit mono WAV; the speed setting applies.

## Environment
- Python 3.12 in `book-reader\.venv312` (kokoro 0.9.4 needs Python < 3.13)
- `kokoro==0.9.4`, `torch==2.9.1` (torch 2.16.0 broke a Kokoro dependency)
- The separate `kokoro-env` is not used.

## Tests
- `test_p0_kokoro_tts.py`: three voices, speed, unknown voice, Piper: passed
- `run_tests.py`: 11/11 suites passed
- `/api/status` and `/api/tts` checked in-process: passed

## Run
    cd C:\Projects\Populate\book-reader
    .\.venv312\Scripts\uvicorn.exe app:app --port 7860

## Limitations
- First use of a voice downloads files from Hugging Face.
- Docker image with torch is much larger and has not been built or tested.
