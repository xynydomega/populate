# Groq Migration P0 — Vesting Plan

*Planned 2026-12-25, approved*

## Approved Plan
- Replace llama.cpp/Qwen dependency with **Groq API** for free, fast inference.
- New module: `groq_client.py` with `GroqClient` class calling `https://api.groq.com/openai/v1/chat/completions` (model = `openai/gpt-oss-20b`, current free model; `llama3-8b-8192` was decommissioned).
- Cleanup calls Groq with `openai/gpt-oss-20b` for coherent, fast responses; status endpoint returns `GROQ_AVAILABLE` or `401`/`429`/`500`.
- Qwen memory harness stays same, fake_answer mocked or point to real Groq endpoint.
- Model name reporting updated to `llama3-8b-8192` via `/api/status` or cleanup.
- Groq API key in `GROQ_API_KEY` environment variable (in `.env` or System).

## Files to Change
- `groq_client.py` (new)
- `cleanup.py` (replace llama-server with Groq client)
- `call.py` ( Groq HTTP client for harness)
- `app.py` (endpoints call Groq, not llama-server)
- `test_llama_cleanup.py` → `test_groq_cleanup.py` (rename if kept, or delete and start new)
- `test_qm*.py` (update mocks or use real Groq endpoint)
- `run_tests.py` (add P0 tests, remove llama tests if they become legacy)
- `groq_migration.md` (this file)

## Vesting Thresholds (MR approved if all pass)
1. **API key verification** — `curl` against Groq API with `$GROQ_API_KEY` returns model list.
2. **All Groq tests pass** — `python run_tests.py` shows 10+ passing Groq tests (cleanup, Qwen memory, chat).
3. **Manual check** — app `/api/map/chat` returns reply + `process_steps` without 401/429/500.
4. **Docs updated** — LOCAL-LLM.md status and CHANGELOG.md entry with timestamp.
5. **Zapier notification** (optional) — CI badge shows `GROQ_READY=true`.

## What Happens If Groq Fails
- If Groq API key is missing or rate-limited, fallback to llama-server (`LLAMA_URL`) is NOT automatic per this build. Manual switch can be added later.
- Qwen model files remain in `book-reader/models/qwen`, unused but kept in case user wants to switch back.

## Kicks-in Immediately If
- CI badge reads `GROQ_READY`: auto-deploy to production/preview with Groq backend; use HTTPS (groq offers free tier at groq.com).
- CI badge reads `LLAMA_READY`: keep existing setup.

## Manual Test Plan (QM1-QM3c)
- 10 map chat questions covering each phase (see MANUAL-TEST-GO.md or LOCAL-LLM.md).
- Record observations in this vesting file.

## Revisions
- 2026-12-25 09:00: Plan authored (pending user Go).