# AI20 Stack Engine — Build Plan

## Status
- **2026-12-27 21:33:** planned from `AI12-memory-structure_plan.md` § AI20 + § S — STACK.
- **Approved 2026-12-27 21:39** (user: "approved").
- **2026-12-27 21:45: phase 1 built.** `stack_engine.py` (`build_stack` + relationship aggregate); `test_ai20_stack.py` PASS; added to `run_tests.py`.
- **2026-12-28 15:52: phase 2 built.** `merge_entry(stack, contribution)` — merge by normalised concept path; new attributes/behaviours append without dropping old text; existing anchors preserved and unioned; relationships de-duplicated by value; `_refresh_meta` keeps counts current. `test_ai20_stack.py` extended with phase 2 tests.
- **2026-12-28 19:45: phase 3 built.** `detect_contradictions(stack)` (AI20.5) — deterministic contradiction detection for definitions and behaviours; `record_revision(stack, change, root=None)` (AI20.6) — ordered revision history with optional stack-local snapshot persistence under `<root>/_stacks/<stack_id>.json`. `test_ai20_stack.py` extended with 18 phase 3 tests. Full suite **37/37** PASSED 2026-12-28 19:45.
- Spec source: AI12 lines ~881–965 (five stack operations) and ~1791–1810 (AI20.1–AI20.6 + tests).

## Goal
Build a **working memory stack**: retrieve what the project already knows about a topic, merge in new contributions without overwriting, keep anchors, aggregate relationships, flag contradictions, and track revisions — as a pure library the harness can call later (AI21 reconstruct will consume this).

## Cause
AI17/AI18/AI19 store notes, placements and anchors separately. Nothing assembles them into one coherent structure for generation, and nothing detects when two contributions disagree.

## Design
- New file `book-reader\stack_engine.py` (flat, same style as `anchors.py` — not a package yet).
- **No harness/app wiring this feature** (same approach as AI19): call sites adopt the API later.
- Inputs are plain paths/dicts already used by `notes.py` and `anchors.py`.
- Output is one JSON-serialisable **stack** object; never writes over `concept.json` in this feature (read + assemble only; revision tracking records stack-local history under `data/notes/_stacks/` when phase 3 runs).

### Stack shape (v1)

```json
{
  "stack_id": "…",
  "built_at": "ISO-8601",
  "query": {"subject": "…", "concept": "…"},
  "entries": [
    {
      "concept_path": ["Statistics", "Statistics"],
      "note_path": "…",
      "definition": "…",
      "attributes": [],
      "behaviours": [],
      "purpose": "…",
      "relationships": [],
      "anchors": [{"anchor_id": "…", "fragment": {}}],
      "verified": false
    }
  ],
  "relationships": [{"from": "…", "type": "…", "to": "…", "source": "…"}],
  "contradictions": [{"kind": "…", "left": "…", "right": "…", "entry_paths": []}],
  "revisions": [{"rev": 1, "at": "…", "change": "created"}],
  "meta": {"notes_loaded": 0, "anchors_loaded": 0}
}
```

## Build Plan (one phase at a time)

| Phase | Steps | Files |
|---|---|---|
| **1 · AI20.1 retrieval** | `build_stack(root, subject=None, concept=None)` loads matching notes via `notes.build_index` + `notes.load_note`; loads anchors per note via `anchors.anchors_for_note` (missing anchors = empty list); fills `entries` + `meta`; empty query returns subject-scoped (or all non-secret) notes; idempotent pure read | `stack_engine.py` (new), `test_ai20_stack.py` (new), `run_tests.py` |
| **2 · AI20.2–4 merge + anchors + relationships** | `merge_entry(stack, contribution)` — match by normalised concept path (exact rules like AI18: deterministic exact wins); new attributes/behaviours append without dropping old text; existing anchors preserved and unioned; relationships from note + contribution aggregated with de-dupe (`from`,`type`,`to`) | `stack_engine.py`, `test_ai20_stack.py` |
| **3 · AI20.5–6 contradictions + revisions** | `detect_contradictions(stack)` — flag same attribute/concept with conflicting definition/behaviour strings (normalised inequality after trim/casefold; no LLM); `record_revision(stack, change)` appends to `revisions` and optionally persists snapshot under `data/notes/_stacks/<stack_id>.json` (idempotent, no overwrite of notes) | `stack_engine.py`, `test_ai20_stack.py` |

Tests: `test_ai20_stack.py` added to `book-reader\run_tests.py`.  
If a phase needs a file outside this list → **stop and ask**.

## Test (unit, expected)

| Phase | Expected |
|---|---|
| 1 | Stack lists notes for a subject; anchors attached; empty result for unknown subject; secrets excluded via existing note index behaviour |
| 2 | Merge adds new attribute, keeps old; second merge does not duplicate; anchors from both contributions present; relationship de-duped |
| 3 | Conflicting definitions → one `contradictions` row; identical text → none; `revisions` grows; snapshot file written once per call pattern; notes on disk unchanged |

Also: full `python run_tests.py` must stay green (32+ suites + AI20).

## Manual Testing
In a Python shell or temporary script: `build_stack` on a small fixture tree → print entries; merge a contribution → print again; confirm `concept.json` files untouched.

## User Capabilities
Ask for “what do we know about X” as a structured stack (ready for AI21 answers); see contradictions between contributions instead of silent overwrite.

## Depends on
- AI18 placement + AI19 anchors (both unit-tested) for realistic fixtures  
- Not on AI21/AI22  

## Later (not this plan)
- Wire stack into `harness.py` Pass A  
- AI21 reconstruct from stack · AI22 formalise  
- LLM-assisted contradiction judgement (v1 is deterministic string rules only)

## Out of scope
- Changing `concept.json` schema  
- Chat/reader UI  
- Groq calls  
- Creating the `memory_engine/` package layout  

## Approval
**Approved:** 2026-12-27 21:39

<!-- POPULATE-DOC-SYNC-AI20-P3 -->

## Current Implementation Position

**Documentation synchronized:** 2026-12-28 20:31

### Verified baseline

- AI20.1 retrieval: built 2026-12-27 21:45.
- AI20.2–4 merge, anchors and relationships: built 2026-12-28 15:52.
- AI20 Phase 2 full test result: 37/37 passed 2026-12-28 15:55.
- AI20.5–6 contradictions and revisions: built 2026-12-28 19:45; phase 3 tests pass (18/18); full suite **37/37** PASSED 2026-12-28 19:45.

### Completed implementation — Phase 3 (historical)

1. Deterministic contradiction detection implemented (AI20.5).
2. Revision recording implemented (AI20.6).
3. Existing definitions, behaviours, attributes and anchors preserved.
4. Original contribution text preserved.
5. Duplicate contradiction records avoided.
6. Ordered revision history maintained.
7. Stack-local snapshot persistence supported.
8. Source concept.json files never overwritten.
9. test_ai20_stack.py extended.
10. Full test suite run — 37/37 PASSED.
11. Completion records updated after verification.

### Implementation files

- book-reader/stack_engine.py
- book-reader/test_ai20_stack.py

### Documentation after verification

- docs/4-ai/AI20-stack-engine_plan.md
- docs/4-ai/AI20-stack-engine_roadmap.md
- docs/4-ai/AI20-stack-engine_done.md
- CBC PEDIGREE.md
- CHANGELOG.md

### Required verification

- Conflicting definitions produce a contradiction.
- Identical normalized definitions do not produce contradictions.
- Conflicting behaviours are detected.
- Repeated detection does not duplicate contradictions.
- Revisions grow in order.
- Optional stack snapshots persist.
- Source notes remain unchanged.
- Existing AI20 tests remain green.
- Full run_tests.py remains green.

### Completion gate

Phase 3 complete — implementation and tests have actually been executed and recorded.

Source baseline: Populate_Source.pdf, pages 1255–1259.
