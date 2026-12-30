# Completed Components — C.C

**Part of:** Populate → C.B.C (Component Build Catalogue)
**Location:** this folder sits inside the C.B.C, next to each feature's build sheet.

## How it works
1. A feature (e.g. Book Reader) has a build sheet in its own folder (`docs\1-book-reader\BR00-overview_plan.md`) listing components (B0, B1, …).
2. When a component is finished and its tests pass → write **one file for that component** in `completed components\<feature>\` and tick it in the build sheet.
3. When **all** components of the feature are done → drop a `FEATURE-COMPLETED.md` in the same folder. That pronounces the feature completed → move on to the next feature.

## Status

| Feature | Components done | Feature completed? |
|---------|-----------------|--------------------|
| Book Reader | B0, B1, B1b–B1e, B2–B13 | ✅ FEATURE-COMPLETED (2026-12-23) · B13 added 12-24 |
| Mental Map | M1–M4 (tests passed: `mental map\M1-OPEN.md`, `M2-ZOOM.md`, `M3-SHELL.md`, `M4-MANUAL.md`) | Manual passed 12-24; updates + pending questions later |
| Local LLM | L1, L2 (tests passed: `local llm\L1.md`, `L2.md`) | ✅ FEATURE-COMPLETED (2026-12-24) |
| Qwen Memory | QM1, QM2, QM3, QM3b (2026-12-25: `local llm\QM1.md`, `QM2.md`, `QM3.md`, `QM3b.md`) · QM4.1 built 2026-12-25 20:58 · manual passed 2026-12-25 21:45 (`local llm\QM4.1.md`) · QM4.1b built 2026-12-25 21:25 · manual passed 2026-12-25 21:45 (`local llm\QM4.1b.md`) QM4.2 built 2026-12-25 22:08 (`docs-ai\AI15-raw-recall_done.md`) · QM1-QM3c + AI15 manual passed 2026-12-26 | No |
| Qwen Chat | C1, C2, C2b (2026-12-25: `local llm\C1.md`, `C2.md`, `C2b.md`) | No |
| Audio | AU01 kokoro-voices, AU02 offline-audio, AU03 kokoro-saved-audio | No |

## Contents
- `book reader\B0.md`
- `book reader\B1.md`
- `book reader\B1b.md`
- `book reader\B1c.md`
- `book reader\B1d.md`
- `book reader\B1e.md`
- `book reader\B2.md`
- `book reader\B3.md`
- `book reader\B4.md`
- `book reader\B5.md`
- `book reader\B6.md`
- `book reader\B7.md`
- `book reader\B8.md`
- `book reader\B9.md`
- `book reader\B10.md`
- `book reader\B11.md`
- `book reader\B12.md`
- `book reader\B13.md`
- `book reader\FEATURE-COMPLETED.md`
- `mental map\M1-OPEN.md`
- `mental map\M2-ZOOM.md`
- `mental map\M3-SHELL.md`
- `mental map\M4-MANUAL.md`
- `local llm\L1.md`
- `local llm\L2.md`
- `local llm\C1.md`
- `local llm\C2.md`
- `local llm\C2b.md`
- `local llm\QM1.md`
- `local llm\QM2.md`
- `local llm\QM3.md`
- `local llm\QM3b.md`
- `local llm\QM4.1.md`
- `local llm\QM4.1b.md`
- `audio\AU03.md`
