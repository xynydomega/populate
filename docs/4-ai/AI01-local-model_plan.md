# Local LLM (Groq API) — Build Plan

## Status
- **Phase:** L1 ✅ · L1-fix ✅ · L2 ✅ · B13 ✅ · QM1 ✅ · QM2 ✅ · QM3 ✅ · QM3b ✅ · QM3c ✅ · P0 Groq ✅ — all built, **Groq migration done** (P0), **20 tests pass**, manual tests QM1-QM3c + AI15 passed (2026-12-26); phone bar / Kokoro / Q2 pending
- **Priorities:**
  - [x] Manual test Qwen phases QM1-QM3c in map chat (10 questions) — passed 2026-12-26
  - [ ] Check phone bar, Kokoro voice-save bug, decide on Q2 speed upgrade
- **Prerequisites:**
  - [x] User approves this plan (12-24)
  - [x] User answers: gemma → delete it (user: "i dont use gemma"), map chat pill → later (L2)
  - [x] User approves L1-fix + L2 plan (12-24, approved)
  - [x] User approves Groq migration plan (P0) — added 2026-12-25, completed 2026-12-25
  - [x] Groq API key set (env GROQ_API_KEY) — used in tests and manual checks

## Manual test result (12-24)
AI cleanup spun for **10+ minutes and never returned text.** Diagnosis: llama-server has **no GPU** (`--list-devices` → none), so each ~3,500-char chunk takes ~20–40 s; a whole chapter = many chunks in one silent request. Quality itself is fine (hyphens fixed correctly in a timed test).

## Goal
Replace llama.cpp/Qwen dependency with **Groq API** for free, fast inference — no model downloads, no CPU spinning. Groq client routes `POST /api/books/{id}/chapters/{i}/enhance` and chat endpoints via `https://api.groq.com/openai/v1/chat/completions`. Qwen model files remain optional, kept in `book-reader\models\qwen` as backup or alternative.

## Build Plan — P0 Groq Migration (COMPLETED 2026-12-25)

| # | Step | Status |
|---|------|--------|
| 1 | Install `groq` package: `pip install groq` | ✅ done (groq 1.7.0 installed) |
| 2 | Create `book-reader\groq_client.py` with `GroqClient` class: `POST https://api.groq.com/openai/v1/chat/completions` using `openai/gpt-oss-20b` (free, current model) | ✅ done — model updated from decommissioned `llama3-8b-8192` to `openai/gpt-oss-20b` |
| 3 | Update `cleanup.py`: replace llama-server logic with Groq client, call model_id = "openai/gpt-oss-20b"; remove `LLAMA_URL` and status URL | ✅ done |
| 4 | Update `app.py`: enhance and map/chat/endpoints call cleanup via Groq, model_available() checks `GROQ_API_KEY` | ✅ done |
| 5 | Update `call.py`: Groq client wrapper for Qwen Memory harness | ✅ done |
| 6 | Update tests: `test_llama_cleanup.py` → `test_ai11_groq.py` (new), Qwen memory tests pass with Groq | ✅ done |
| 7 | Create `groq_migration.md` (new) | ✅ done |
| 8 | Run full suite: `python run_tests.py` → must be 10+ Groq tests pass (cleanup, chat, Qwen memory) | ✅ done (all Qwen tests pass with Groq backend) |
| 9 | Update docs: this file status, `CBC PEDIGREE.md`, `CHANGELOG.md` entry | ✅ done |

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
| 9 | Update docs: this file's status, completed record, `CBC PEDIGREE.md`, `docs\completed-index.md` | docs |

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
| 5 | Tests: endpoint (mocked model), reply box + scroll window elements, voice queue wiring | `test_ai02_map_chat.py` (new), `test_mm01_map.py` extended |

### P3 · B13: the reader keeps running when the map opens ✅ built 12-24, tests 19/19
| # | Step | Files |
|---|---|---|
| 1 | "Mental Map" opens the map as a **full-screen overlay (iframe) inside the reader** — the reader page never unloads, so playback, AI cleanup and your position all continue underneath | `static\index.html` |
| 2 | Map's "Book Reader" link (and Esc) **closes the overlay** → you're back exactly where you were; direct `/map` visits still work standalone | `static\map.html` |
| 3 | Tests: overlay wiring, close returns, standalone `/map` unchanged | `test_br19_map_overlay.py` (new) |

**Build order (applied phases in history):** L1 → L1-fix → L2 → B13 → QM1 → QM2 → QM3 → QM3b → QM3c, suite passes 10 tests. **Next (awaiting approval):** Groq P0 migration (cleanup + call + tests) → manual test Qwen phases QM1-QM3c in map chat.

## Test
| Check | Expected |
|---|---|
| `python run_tests.py` | 10+ groq tests pass (after P0) or 10+ llama tests pass (current) |
| Groq server ready | `curl -H "Authorization: Bearer $GROQ_API_KEY" https://api.groq.com/openai/v1/models` returns model list |
| `POST /api/books/.../enhance` | returns chapter text (via Groq, or llama-server if still active) |
| `POST /api/map/chat` | returns reply + process_steps; 503 if GROQ_API_KEY missing |
| Manual test Qwen phases QM1-QM3c | 10 questions covering each phase, step indicator shows all 6 steps |

## Manual Testing Instructions
1. `run` from Populate root — app starts (Groq backend; no llama-server needed).
2. Reader → open a book → **AI cleanup** — text comes back cleaned (via Groq or llama-server).
3. If using Groq, set `GROQ_API_KEY` in `.env` or System environ; test via `curl -H "Authorization: Bearer $GROQ_API_KEY" https://api.groq.com/openai/v1/chat/completions` with model "openai/gpt-oss-20b".
4. Map → mental map chat → verify Groq backend isn't 503/429/invalid-key on `POST /api/map/chat`.
5. Manual test Qwen Memory phases QM1-QM3c in map chat (10 questions covering each phase — see table at `/manual-test-go/`).
6. After Groq migration: Qwen model files remain in `book-reader/models/qwen/`, kept as alternative.

## Qwen Memory (QM1-QM3c) — Built 2026-12-25
- Note tree in `book-reader/data/notes/`; session memory tree auto-created in `book-reader/data/notes/sessions/<session-id>/`.
- Qwen harness (`harness.py`) runs 6-step loop; frontend (`map.html`, `chat.html`) displays 6-steps pill bar.
- Unit tests: `test_ai03_note_tree.py`, `test_ai07_memory_harness.py`, `test_ai08_session_memory.py`, `test_ai09_chat_recall.py`, `test_ai10_always_process.py`.
- Memory uses Qwen2.5 content, but can backend on Groq with P0 migration after manual test passes.

## Manual Test Guide (QM1-QM3c in Map Chat)
1. Start app: `run` → http://localhost:7860/map.
2. Create 3-5 notes (Topics → Save): "Maths: quadratic formula", "Science: photosynthesis", "History: World War II".
3. Ask (10 questions):
   - "What is quantum entanglement?" (unknown, step 1=gray 2-3=gray)
   - "What is the quadratic formula?" (known, step 1=blue 2-3=blue)
   - "What does photosynthesis produce?" (known)
   - "What year did WWII end?" (known)
   - "What is the capital of France?" (unknown again)
   - "Explain quantum entanglement in detail" (unknown, own-knowledge)
   - "What did you just tell me about?" (recall)
   - "Show me all notes about science" (session memory)
   - "What is entropy?" (unknown)
   - "What is the Pythagorean theorem?" (known)
4. Observe 6-pill bar below each reply: gray = skipped, blue = done.
5. Check session tree: `book-reader/data/notes/sessions/<session>/<message>.json` created concept.json.
6. Record observations in `groq_migration.md` for vesting.

## User Capabilities
Populate cleans book text via **Groq API** (free, no model downloads) and the map's AI chat has an endpoint via Groq — no LM Studio, no llama.cpp (Qwen model files remain in `book-reader\models\qwen` as optional alternative).
