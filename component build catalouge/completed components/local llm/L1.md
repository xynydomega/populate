# Local LLM L1 — Qwen on llama.cpp

**Status:** built 12-24, tests passed 12-24 (17/17). Manual test found slow-silent cleanup → **L1-fix built same day**. **Manual re-test passed 12-24: works, but slow on CPU** (Q2 speed upgrade offered, undecided).

## Summary
AI cleanup runs on **Qwen2.5-Coder-1.5B** served by **llama.cpp** (`llama-server` on `:8080`) instead of LM Studio. The model was copied to `book-reader\models\qwen\` and byte-verified **before** anything was deleted. LM Studio was already uninstalled as a program; its leftovers (`.lmstudio`, `lm-studio-updater` — including the 3.3 GB gemma model you don't use) were removed after the copy check.

## Tests
New `test_llama_cleanup.py`: default URL is `localhost:8080/v1`, model preference picks qwen, falls back to first model, file-path ids shortened for the badge, `available()` False when down, chunking intact, `/api/status` returns `llm`/`llm_model` (no `gemma`). **Passed (12-24).** Full suite **17/17** (run twice).

Live smoke test (12-24): `run-llama.bat` → `GET /v1/models` lists the qwen gguf · chat completion replies `OK` · `/api/status` = `{"llm": true, "llm_model": "qwen2.5-coder-1.5b-instruct-q4_k_m"}`.

## Files
- `run-llama.bat` (new — starts llama-server, skips if :8080 busy)
- `run.bat` (calls run-llama.bat first)
- `cleanup.py` (`LLAMA_URL` → :8080, prefers qwen, shortens path ids)
- `app.py` (`/api/status` → `llm`/`llm_model`, 503 message)
- `static\index.html` (badge + button read `llm` keys)
- `test_llama_cleanup.py` (new), `run_tests.py` (suite registered)
- `book-reader\models\qwen\qwen2.5-coder-1.5b-instruct-q4_k_m.gguf` (1,066 MB — **not in Git**, same rule as paradee)

## What you can do
`run` from Populate root starts llama-server + the app together. Open a book → **AI cleanup** rewrites a chapter with your own Qwen, badge shows "Local AI: qwen2.5-coder-1.5b-instruct-q4_k_m". No LM Studio, no cloud.

## L1-fix (12-24)
Manual test: cleanup spun 10+ min with no text (CPU-only model, whole-chapter silent request). Fix: enhance is now a **background job** — POST returns 202 instantly, frontend polls `GET .../enhance/status`, button counts **"Cleaning N/M…"** (chunks of 2,500 chars), each finished chunk is **saved and shown immediately** (partial text + sentences update live), per-chunk timeout 300 s, 30-min safety cap, 409 if already running, chapter-switch guard in the poll loop. Tests: `test_enhance_job_flow` (202 → poll → done, partial save verified), `test_enhance_503_when_down`. **17/17 passed.**

## Known limits
Model file is not in Git/Docker — copy it in when deploying. Map chat pill + Organise still unwired (L2). llama-server runs in its own window; close it to free ~1 GB RAM. If :8080 is busy, run-llama.bat skips starting (assumes a server is already there).
