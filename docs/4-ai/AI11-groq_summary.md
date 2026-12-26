# Local LLM — Build Plans Summary

(Currently applied phase is in this file. New plans are numbered P0, P1, P2, etc.)

| ID | Phase | Status | Plan | Files | Status Link |
|---|---|---|---|---|---|
| **Applied (2026-12-25)** | L1 · L1-fix · L2 · B13 · QM1 · QM2 · QM3 · QM3b · QM3c | ✅ 10/10 tests pass | LOCAL-LLM.md | `cleanup.py`, `app.py`, `harness.py`, `notes.py`, `map.html`, `chat.html`, tests | [Ĝrain/Local-LLM](component build catalouge/local llm/LOCAL-LLM.md) |
| **Next** | **P0 Groq Migration** | 📋 Plan written, ⏭ awaiting approval | groq_migration.md | `groq_client.py`, `cleanup.py`, `call.py`, `app.py`, tests | [groq_migration.md](component build catalouge/local llm/groq_migration.md) |
| **Done** | QM1-QM3c Manual Test | ✅ passed 2026-12-26 (10 questions in map chat) | MANUAL-TEST-GO.md | — | — |

## Build Plan Files

### LOCAL-LLM.md
- L1, L1-fix, L2, B13: llama.cpp + Qwen2.5-Coder-1.5B model.
- Qwen Memory QM1-QM3c: 6-step harness + frontend step indicator.
- Current: 10/10 unit tests pass.

### groq_migration.md
- **P0**: Migrate cleanup + call → Groq API (`LLAMA3-8B-8192`).
- Groq client `groq_client.py` with validation; fallback earmarked for later.
- Vesting thresholds, CI badge, manual test Q1–Q10.

## Actions Needed Before Starting Groq Migration

1. **Get Groq API key**: https://console.groq.com/developers/api-keys
2. **Set environment**: `GROQ_API_KEY=your_key_here` (in `.env` or System envars)
3. **Give Go**: confirm you want this, then I’ll proceed with code changes.