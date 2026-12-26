# B7 — Tests + deploy ✅

**Feature:** Book Reader
**Completed:** 2026-12-22

## What was done
- **`run_tests.py`** — one command runs all 6 unit suites in build order (pages → progress → search → settings → b5 → b6), stops on first failure; `test_e2e.py` documented separately (needs live server)
- **`.dockerignore`** — excludes `.venv`, `books/`, `voices/`, `__pycache__`, `*.wav`, `.git`, test files from the image (previously `COPY . .` would have shipped the whole Windows venv)
- **README Deploy section** — HF Spaces (frontmatter already set: `sdk: docker`, `app_port: 7860`), local Docker commands, local uvicorn, limits documented
- **Docker audit (no Docker on this machine — verified by inspection):** all imports covered by `requirements.txt`; port 7860 consistent across Dockerfile/README/uvicorn; `models/doclayout_yolov8n.onnx` (12 MB) ships in repo; voice download failure can't crash boot (lifespan try/except)

## Code
- `book-reader\run_tests.py` (new)
- `book-reader\.dockerignore` (new)
- `book-reader\README.md` — Run/Tests/Deploy/Limits sections

## Verified
- `python run_tests.py` → **ALL 6 SUITES PASSED** (B1, B2, B3, B4, B5, B6)
- `test_e2e.py` — live-server test (upload + chapter + TTS), run separately against `uvicorn app:app --port 7860`

## Plan sheet:
`..\..\docs\1-book-reader\BR12-tests-deploy_plan.md`

**Status:** B0–B7 all complete. Remaining unscheduled: P1 SQLite storage; P2 (OCR, HTML files, bookmarks, phone bottom-bar).
