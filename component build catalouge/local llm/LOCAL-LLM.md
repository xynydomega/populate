# Local LLM (llama.cpp + Qwen) — Build Plan

## Status
- **Phase:** L1 ✅ · L1-fix ✅ · L2 ✅ · B13 ✅ — all built 12-24, **19/19 suites passed**, LM Studio removed 12-24 · **manual tests pending (🧪)**
- **Prerequisites:**
  - [x] User approves this plan (12-24)
  - [x] User answers: gemma → delete it (user: "i dont use gemma"), map chat pill → later (L2)
  - [x] User approves L1-fix + L2 plan (12-24, approved)

## Manual test result (12-24)
AI cleanup spun for **10+ minutes and never returned text.** Diagnosis: llama-server has **no GPU** (`--list-devices` → none), so each ~3,500-char chunk takes ~20–40 s; a whole chapter = many chunks in one silent request. Quality itself is fine (hyphens fixed correctly in a timed test).

## Goal
Serve the local **Qwen2.5-Coder-1.5B** model with **llama.cpp** (`llama-server`, already installed via winget) instead of LM Studio, and point Populate's "AI cleanup" feature at it. Then **uninstall LM Studio** — after the Qwen model file is safely copied out.

## Facts found
- Populate already calls a local OpenAI-compatible API: `book-reader\cleanup.py` → `LMSTUDIO_URL` (default `localhost:1234` = LM Studio), used by `POST /api/books/{id}/chapters/{i}/enhance` (`app.py:388`).
- `llama-server.exe` 0.7.0 already on this PC (winget `ggml.llamacpp`), OpenAI-compatible at `localhost:8080/v1`.
- LM Studio holds 2 models: **Qwen2.5-Coder-1.5B Q4_K_M (1,066 MB)** ← the one to keep, and gemma-4-E2B Q4_K_M (3,269 MB) + mmproj (941 MB) ← AI cleanup currently prefers "gemma".
- Deleting LM Studio deletes both model files — Qwen must be copied out first.

## Build Plan (L1 — one phase, then test)

| # | Step | Files |
|---|---|---|
| 1 | Copy `qwen2.5-coder-1.5b-instruct-q4_k_m.gguf` → `book-reader\models\qwen\`, verify size (1,066 MB). **Nothing is deleted until this is verified.** | `book-reader\models\qwen\` (new, not in Git — same rule as `models\paradee`) |
| 1b | ~~copy gemma~~ **decided: delete gemma with LM Studio** (user doesn't use it) | — |
| 2 | New `run-llama.bat` at repo root: starts `llama-server.exe -m <qwen path> --port 8080` (skips if 8080 already listening) | `run-llama.bat` (new) |
| 3 | `run.bat` starts llama-server in the background before uvicorn, so `run` gives you everything | `run.bat` |
| 4 | `cleanup.py`: `LLAMA_URL` env var, default `http://localhost:8080/v1`; remove `LMSTUDIO_URL`; `model_id()` prefers `qwen` | `cleanup.py` |
| 5 | Status + badge report the llama.cpp model instead of "gemma" | `app.py`, `static\index.html` |
| 6 | New `test_llama_cleanup.py`: model preference, chunking, enhance returns 503 when server is down; registered in the suite list | `test_llama_cleanup.py` (new), `run_tests.py` |
| 7 | Run the full suite: `python run_tests.py` (must be 17/17) | — |
| 8 | Uninstall LM Studio + remove `.lmstudio` — **only after step 1 verified** | system, not repo |
| 9 | Update docs: this file's status, completed record, `CBC PEDIGREE.md`, `completed components\README.md` | docs |

**Deferred (L2, not in this build):** wire the Mental Map chat pill + Organise placeholder to the same Qwen endpoint — **user chose: later (12-24)**. L2 is now specified below.

## Tuning (12-24)
- **Benchmarks** on the i7-4600U (2c/4t, CPU-only — Haswell iGPU has no Windows Vulkan driver for llama.cpp): default ≈ 5.1 tok/s, `-t 4` 6.83, `-t 2` 5.98, **`-t 3` 7.16 → chosen** (~+40% vs default).
- `run-llama.bat` now starts llama-server with `-t 3` (server restarted with it, 12-24).
- Chat prompt hardened + `max_tokens` 220 → 300 (12-24): replies under 60 words, plain text, never stop mid-sentence — fixes the cut-off reply from the manual test.
- Note: chunking chat replies would **not** speed generation (same tokens, more overhead); offered streaming (voice starts on sentence 1) as a future option — user has not requested it yet.

## Build Plan — L1-fix + L2 (written 12-24, awaiting approval)

### P1 · L1-fix: cleanup shows progress instead of a 10-minute spinner ✅ built 12-24, tests 17/17
Root cause: one silent request for the whole chapter; CPU-only inference; no feedback.

| # | Step | Files |
|---|---|---|
| 1 | Enhance becomes a **background job** with a status endpoint (same pattern as the parser's `_PARSE_STATUS`): `POST .../enhance` starts it and returns at once; `GET .../enhance/status` reports `{state, chunk, total}` | `app.py` |
| 2 | Chunks (2,500 chars) are cleaned **one at a time**; each finished chunk is **saved into the chapter immediately** → the text on screen updates as the AI works ("where the AI currently is") | `app.py`, `cleanup.py` |
| 3 | Per-chunk timeout 300 s; button shows **"Cleaning 2/5…"** with live chapter refresh; toast when done; error toast if the model stops | `cleanup.py`, `static\index.html` |
| 4 | Tests: job lifecycle, chunk progress, partial save — mocked model (no real llama-server in tests) | `test_llama_cleanup.py` |

### P2 · L2: chat box on the map — Qwen replies, voice reads, 25-word window ✅ built 12-24, tests 18/18
| # | Step | Files |
|---|---|---|
| 1 | `POST /api/map/chat` `{message}` → Qwen via the llama.cpp client, map-assistant system prompt; 503 if model down | `app.py`, `cleanup.py` |
| 2 | Reply box above the chat pill: fixed height ≈ **25 words visible**, full reply inside, **user-scrollable**; box appears only when the reply is ready — **generation stays hidden** (no streaming text) | `static\map.html` |
| 3 | Voice reads the reply: split into sentences → existing `/api/tts` (Kokoro/Paradee, reader's saved voice+speed) plays them in order; **box auto-scrolls to the sentence being read**; you can scroll manually any time — the next sentence re-aligns it | `static\map.html` |
| 4 | Send again (or stop) ends current playback; voice preference fetched from `/api/settings` | `static\map.html` |
| 5 | Tests: endpoint (mocked model), reply box + scroll window elements, voice queue wiring | `test_map_chat.py` (new), `test_m1_map.py` extended |

### P3 · B13: the reader keeps running when the map opens ✅ built 12-24, tests 19/19
| # | Step | Files |
|---|---|---|
| 1 | "Mental Map" opens the map as a **full-screen overlay (iframe) inside the reader** — the reader page never unloads, so playback, AI cleanup and your position all continue underneath | `static\index.html` |
| 2 | Map's "Book Reader" link (and Esc) **closes the overlay** → you're back exactly where you were; direct `/map` visits still work standalone | `static\map.html` |
| 3 | Tests: overlay wiring, close returns, standalone `/map` unchanged | `test_b13_overlay.py` (new) |

**Build order:** P1 → verify → P2 → verify → P3 → full suite. Built with subagents (one per phase), each phase reviewed + tested before the next. Suite goes 17 → 20.

## Test
| Check | Expected |
|---|---|
| `python run_tests.py` | 17/17 suites pass |
| `run-llama.bat` then `curl localhost:8080/v1/models` | lists the qwen model |
| `GET /api/status` with llama-server up | `llm_model: qwen2.5-coder-1.5b...` |
| AI cleanup enhance with server up | chapter text rewritten, no commentary |
| AI cleanup enhance with server down | 503 "local model not running" (unchanged behaviour) |

## Manual Testing Instructions
1. `run` from Populate root — a llama-server window opens too.
2. Reader → open a book → **AI cleanup** — text comes back cleaned.
3. Unplug/stop llama-server → AI cleanup shows the not-running message.
4. After LM Studio is gone: Qwen model still sits in `book-reader\models\qwen\`, app still works.

## User Capabilities
Populate cleans book text with your own Qwen model running locally through llama.cpp — no LM Studio, no cloud, and the map's AI chat has an endpoint ready for L2.
