# PLAN — Populate Project

## Objective
Set up harness approval for the Populate project so management files and code edits are tracked and approved per AGENTS.md, with approval records stored in-project under `state/`.

## Files to modify

| File | Action |
|---|---|
| `book-reader/harness.py` | Edit |
| `book-reader/notes.py` | Edit |
| `book-reader/app.py` | Edit |
| `book-reader/chats.py` | Edit |
| `book-reader/db.py` | Edit |
| `book-reader/parsers.py` | Edit |
| `book-reader/layout.py` | Edit |
| `book-reader/tts.py` | Edit |
| `book-reader/parts.py` | Edit |
| `book-reader/audio_jobs.py` | Edit |
| `book-reader/cleanup.py` | Edit |
| `book-reader/groq_client.py` | Edit |
| `book-reader/call.py` | Edit |
| `book-reader/sentence_parser.py` | Edit |
| `book-reader/semantic_helper.py` | Edit |
| `book-reader/relationship_detector.py` | Edit |
| `book-reader/relationship_store.py` | Edit |
| `book-reader/relationship_validator.py` | Edit |
| `book-reader/component_placer.py` | Edit |
| `book-reader/anchors.py` | Edit |
| `book-reader/stack_engine.py` | Edit |
| `book-reader/reconstruction_engine.py` | Edit |
| `book-reader/formalisation_engine.py` | Edit |
| `book-reader/blocks.py` | Edit |
| `book-reader/static/index.html` | Edit |
| `book-reader/static/map.html` | Edit |
| `book-reader/static/chat.html` | Edit |
| `book-reader/run_tests.py` | Edit |
| `book-reader/testutil.py` | Edit |
| `CBC PEDIGREE.md` | Edit |
| `CHANGELOG.md` | Edit |
| `docs\1-book-reader\*_plan.md` | Create |
| `docs\1-book-reader\*_roadmap.md` | Create |
| `docs\1-book-reader\*_done.md` | Create |
| `docs\2-audio\*_plan.md` | Create |
| `docs\2-audio\*_roadmap.md` | Create |
| `docs\2-audio\*_done.md` | Create |
| `docs\3-mental-map\*_plan.md` | Create |
| `docs\3-mental-map\*_roadmap.md` | Create |
| `docs\3-mental-map\*_done.md` | Create |
| `docs\4-ai\*_plan.md` | Create |
| `docs\4-ai\*_roadmap.md` | Create |
| `docs\4-ai\*_done.md` | Create |

## Implementation steps

1. Create `PLAN.md` with approved targets and test commands.
2. Run `node approve-plan.mjs C:\Projects\Populate` to write the approval record to `C:\Projects\Populate\state/`.
3. Execute approved steps one phase at a time per AGENTS.md §5.
4. Run tests via `python run_tests.py` (from `.venv312`) after each phase.
5. Update build plan status, completed record, and `CBC PEDIGREE.md` after each phase.
6. Log changes to `CHANGELOG.md` per rule 7.

## Tests

- `book-reader/run_tests.py` — full unit test suite
- Individual suite files: `test_<code><number>_<name>.py`

## Test commands

- `python run_tests.py`

## Awaiting human approval

This plan is ready for your review. Run:

```
node C:\Users\XYNYDOMEGA\.config\opencode\plugins\global-harness\approve-plan.mjs C:\Projects\Populate
```

to write the approval record to `C:\Projects\Populate\state/`.
