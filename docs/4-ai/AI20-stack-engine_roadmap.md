# AI20 Stack Engine — Roadmap

**Feature:** AI20 (stack engine) · folder `docs\4-ai\`  
**Roadmap created:** 2026-12-27 21:33  
**Spec:** `AI12-memory-structure_plan.md` § AI20 · § S — STACK  
**Plan:** `AI20-stack-engine_plan.md`

## Phases

| # | Phase | IDs | Status |
|---|---|---|---|
| 1 | Existing knowledge retrieval (`build_stack`) | AI20.1 | ✅ built 2026-12-27 21:45 (unit pass) |
| 2 | Concept merging + anchor accumulation + relationship aggregation | AI20.2–4 | ✅ built 2026-12-28 15:52 (unit pass, full suite green) |
| 3 | Contradiction detection + revision tracking | AI20.5–6 | ✅ built 2026-12-28 19:45 (unit pass, full suite green) |

Marks: ✅ done · 🧪 unit pass, manual pending · ⏭ next · ⬜ later

## Order / dependencies

```
AI17 ✅ → AI18 🧪 → AI19 🧪 → [AI20 here] → AI21 → AI22
                              ↑ you are here (after manual Unit 3 if possible)
```

- **Before AI20 build:** user approval of plan phases  
- **After AI20:** AI21 reconstruction consumes the stack · AI22 formalise  
- **Manual:** PHY101 Unit 3 run still 🧪 for AI18/19 — can run in parallel, not a hard code dependency  

## Next (historical — retained for reference)

1. User: Approved YYYY-MM-DD HH:MM on plan (phase 1 first) — completed 2026-12-27 21:39
2. Build phase 1 → tests → docs — completed 2026-12-27 21:45
3. Tick row above — completed

All three phases are now built (see phase table above).

## Out of roadmap (this feature)
Harness wiring · UI · LLM contradictions · `memory_engine/` package

<!-- POPULATE-ROADMAP-SYNC-AI20 -->

## Current Roadmap Checkpoint

**Synchronized:** 2026-12-28 20:31

| Phase | Component | Current status |
|---|---|---|
| AI20.1 | Existing knowledge retrieval | Built |
| AI20.2 | Concept merging | Built |
| AI20.3 | Anchor accumulation | Built |
| AI20.4 | Relationship aggregation | Built |
| AI20.5 | Contradiction detection | Built |
| AI20.6 | Revision tracking | Built |

## Verified baseline

- Phase 1: built 2026-12-27 21:45.
- Phase 2: built 2026-12-28 15:52.
- Phase 3: built 2026-12-28 19:45.
- Full suite: 37/37 passed 2026-12-28 19:45.
- AI20 feature complete.

## Immediate order

1. AI20 feature complete — documentation synchronized.
2. Next feature: AI21 reconstruction consumes the stack.

## Dependency chain

AI17 -> AI18 -> AI19 -> AI20 -> AI21 -> AI22

## Still outside AI20

- Harness wiring.
- Reader UI.
- LLM contradiction judgement.
- memory_engine package restructuring.

Source baseline: Populate_Source.pdf, pages 1255–1259.
