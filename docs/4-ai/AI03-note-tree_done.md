# Qwen Memory QM1 — Note Tree

**Built:** 2026-12-25 (approved 2026-12-25).

## Summary
`notes.py` saves, checks, reloads and searches Qwen's note tree in `data\notes\`. An aspect needs its parent concept first. Chat does not use it yet.

## Tests
`test_ai03_note_tree.py` passed; `run_tests.py` 20/20 passed (2026-12-25).

## Files
- `notes.py` (new)
- `test_ai03_note_tree.py` (new)
- `run_tests.py`

## What you can do
Nothing visible yet. QM2 connects it to chat.

## Known limits
A note must have a source sentence, but the code does not check it against the book, or that it is true.

## Manual test
Manual test passed 2026-12-26: in the map chat manual round (10 questions), questions about the noted concepts (gravity, water cycle, photosynthesis) were answered from the matched note.
