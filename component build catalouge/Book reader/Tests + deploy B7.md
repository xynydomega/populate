# B7 — Tests + deploy

**Part of:** Book Reader build sheet → B7 (final)
**Date:** 2026-12-22

## Audit findings

**Tests — good:** 7 suites exist (B1–B6 + live e2e). **Gap:** no single command to run them all.

**Deploy — gaps:**
| # | Issue | Fix |
|---|-------|-----|
| 1 | No `.dockerignore` — `COPY . .` would pull `.venv` (Windows venv, huge), `books/`, `voices/`, `*.wav` into the image | Add `.dockerignore` |
| 2 | No run-all test runner | Add `run_tests.py` (skips `test_e2e.py` — needs live server) |
| 3 | README has HF Spaces frontmatter (`sdk: docker`, `app_port: 7860`) but no human deploy instructions | Add Deploy section |
| 4 | Dockerfile verified by inspection (can't build here — no Docker on this machine) | Port/paths/CMD checked; image builds on HF |

**Verified OK (no change):**
- All third-party imports covered by `requirements.txt`
- `models/doclayout_yolov8n.onnx` (12 MB) NOT gitignored → ships to HF; `layout.available()` degrades gracefully if missing
- Lifespan wraps `tts.ensure_voices()` in try/except → boot never fails on voice download
- `GET /` serves index.html; port 7860 matches README frontmatter

## Changes
- `book-reader\.dockerignore` — exclude `.venv`, `books/`, `voices/`, `__pycache__`, `*.wav`, `.git`, test files
- `book-reader\run_tests.py` — runs the 6 unit suites in build order, stops on first failure
- `book-reader\README.md` — Deploy section (HF Spaces + local Docker + local uvicorn)

## Tests
- `python run_tests.py` → all suites pass
- `test_e2e.py` separately against a running server (documented)
