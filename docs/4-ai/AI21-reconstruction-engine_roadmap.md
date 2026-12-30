# AI21 Reconstruction Engine — Roadmap

**Feature:** AI21 (reconstruction engine) · folder `docs\4-ai\`  
**Roadmap created:** 2026-12-29 05:58  
**Roadmap revised:** 2026-12-29 06:22 — added MiniLM semantic assistance layer (reuses `book-reader/semantic_helper.py`).  
**Spec:** `AI12-memory-structure_plan.md` § AI21  
**Plan:** `AI21-reconstruction-engine_plan.md`

## Phases

| # | Phase | IDs | Status |
|---|-------|-----|--------|
| 1 | Question intent + knowledge selection | AI21.1–2 | ✅ built 2026-12-29 06:45 (unit pass, 18 tests) |
| 2 | Response ordering + candidate generation | AI21.3–4 | ✅ built 2026-12-29 06:55 (unit pass, 11 tests) |
| 3 | Conversation continuity + orchestrator | AI21.5 + reconstruct() | ✅ built 2026-12-29 07:00 (unit pass, 5 tests) |

Marks: ✅ done · 🧪 unit pass, manual pending · ⏭ next · ⬜ later

## Order / dependencies

```
AI17 ✅ → AI18 🧪 → AI19 🧪 → AI20 ✅ → [AI21 here] → AI22
```

- **Before AI21 build:** user approval of plan phases.
- **After AI21:** AI22 formalisation consumes the reconstruction.
- **Dependency:** AI20 Stack Engine complete; `book-reader/semantic_helper.py` (MiniLM) available.

## Next

1. User: Approved 2026-12-29 06:25 on plan — completed.
2. Build phase 1 → tests → docs — completed 2026-12-29 06:45.
3. Tick row above — completed ✅.
4. Build phase 2 → tests → docs — completed 2026-12-29 06:55.
5. Tick row above — completed ✅.
6. Build phase 3 → tests → docs — completed 2026-12-29 07:00.
7. Tick row above — completed ✅.
8. Run complete test suite — completed (34 tests pass).
9. Mark AI21 complete — all five operations implemented.
10. Proceed to AI22.

## Out of roadmap (this feature)

- AI22 formalisation engine.
- Reader UI integration.
- Live Groq calls (tests use mock generators).
- Creating a new MiniLM module (reuse `book-reader/semantic_helper.py`).

## Dependency chain

AI17 -> AI18 -> AI19 -> AI20 -> AI21 -> AI22

## Still outside AI21

- AI22 implementation.
- Reader UI.
- memory_engine package restructuring.
- New semantic module (reuse `semantic_helper.py`).

Source baseline: Populate_Source.pdf, pages 1254–1256 and 1267–1268.
