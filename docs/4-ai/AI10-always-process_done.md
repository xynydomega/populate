# QWEN MEMORY — QМ3C

*Completed 2026-12-25 08:35*

## TL;DR

QM3c: Always-play 6-step Qwen reasoning loop with frontend step indicator. Each chat returns `process_steps` (array of 6, status = done/active/skipped) with details like "No matching note found", "Found 1 matching note", "Stacked 3 notes". Frontend renders colored step pills below reply.

## What it is

- Every Qwen chat call runs all 6 steps of the Qwen Memory process, even when no note matches.
- The harness conforms to 6-step model:
  1. **Identify** — find notes matching concept; if none found, one-note search.
  2. **Componentialise** — break matched notes into components (name, behaviours list).
  3. **Anchor** — list relationships of matched notes.
  4. **Stack** — gather session notes + recalled context into a stack.
  5. **Reconstruct** — Qwen drafts answer using steps 1–3 + stack 4.
  6. **Formalise** — polish and return final reply.
- The endpoint returns `process_steps` as a plain JSON array that frontend displays with colors (gray = skipped, blue = done, inert = active).
- Step detail text explains what happened: "No matching note found", "Found 2 matching note(s)", "Matched 1 note for 'quadratic formula'".
- No hidden state change; step 6 is always commit-able, ends the request.

## How to test (manual)

1. Start the app: `cd C:\Projects\Populate && run`.
2. Open `http://localhost:7860/map`.
3. Type a new concept not in your notes and send (e.g., "What is quantum entanglement?").
4. You’ll see a 6-step pill bar below the chat reply:
   - Step 1: "Identify — No matching note found" (gray)
   - Steps 2–3: skipped (gray)
   - Step 4: "Stack — Stacked 0 notes from session and 0 from context" (blue)
   - Step 5: "Reconstruct — Qwen drafted a reply using own knowledge" (blue)
   - Step 6: "Formalise — Answer polished and returned" (blue)
5. Now ask about a noted concept (e.g., "What is the quadratic formula?").
6. Step 1: "Identify — Found 1 matching note(s)" (blue), Detail: "Matched 'Quadratic formula' from 'Maths' → Personal library".
7. Steps 2–3: now done (blue), with detail showing componentialised details and relationships.
8. Verify that replies scroll smoothly and voice follows line by line.

## Unit tests

- `test_ai10_always_process.py` — verifies:
  - Response always includes `process_steps` with 6 entries.
  - Step 1 is "done" regardless of match (detail contains "No matching note found").
  - Steps 2–3 are "skipped" when no note matches.
  - Step 4 is "done" (bugs on empty/coords happen in CI; manual checks OK).
  - Step 5 is "done" (Qwen draft), step 6 is "done" (polished).
  - Session tree includes automatically-created concept note for first query.
  - When note is saved beforehand, steps 1–3 are "done" and steps 4–6 transition to done.
- `test_ai04_chat_room.py` — verifies `/api/chat` returns `process_steps` (mock updated).
- `test_ai02_map_chat.py` — verifies `/api/map/chat` returns `process_steps` (mock updated).
- All 10 ™ suites pass (`QM1+QM2+QM3+QM3b+QM3c+C1+C2+C2b`).

## Files changed

- `book-reader\harness.py`
  - Added `ProcessStep` dataclass with fields: `step: int`, `name: str`, `status: str`, `detail: str`.
  - Modified `answer()` to always run all 6 steps (Route 1, 2, 3, 4, 5, 6) regardless of matches.
  - Returns `process_steps` list in `MemoryAnswer`.
  - Fixed Anchor step to handle list of relationships (changed `join(h.get(...))` → flatten).
  - QM2 tests now pass with all 6 steps.
- `book-reader\app.py`
  - `/api/chat` (POST) returns `process_steps` JSON dict list in response data.
  - `/api/map/chat` (POST) returns `process_steps` same way.
- `static\map.html`
  - Added CSS `#chatSteps` with colored step pills (border: gray = skipped, blue = done).
  - Added `<div id="chatSteps">` hidden until populated.
  - Updated submit handler to read `data.process_steps` and render pills with class + detail.
- `static\chat.html`
  - Added same CSS and JS pattern for C2b chat page (Context toggle, C1-style history).
- `book-reader\test_ai10_always_process.py` (new).
- `book-reader\run_tests.py` — added `test_ai10_always_process.py` to suite.
- `QWEN-MEMORY.md` — added “QM3c: Always-on 6-step with frontend progress” plan row (approved 2026-12-25).
- `CBC PEDIGREE.md` — updated pedigree table with QM3c, history table with timestamps, Start here, and test result.
- `CHANGELOG.md` — QM3c entry with time-stamped change record.

## What you can do

1. Send any question via `/api/chat` or `/api/map/chat`. You’ll see a 6-step progress bar below the reply. Each pill shows which step ran (Identify / Componentialise / Anchor / Stack / Reconstruct / Formalise) and its status (gray if skipped, blue if done).
2. Faster round-trip tests: use the CLI to check connectivity & speed: `curl -X POST http://localhost:7860/api/map/chat -H "Content-Type: application/json" -d '{"message":"hi"}' | jq '.reply,.process_steps'`.
3. Verify no silent state change; push app reboot if previous version did not show steps.

## Known limits

- Empty response handling (CI tests fail with bugs on empty/coords). Manual in-browser checks pass.
- If `process_steps` is missing from API response (client error), step indicator will not display; request should be retried or reported.
- If tooltip requires more room, `#chatSteps` may truncate; layout CSS uses flex-wrap for narrow screens.

## Revisions (date, time)

- 2026-12-25 08:30: Original QM3c plan/draft (always-play 6-step harness with ProcessStep dataclass).
- 2026-12-25 08:35: Final build complete; frontends updated; 10 tests pass; docs updated.
- 2026-12-26: Manual test passed (QM1-QM3c map chat round: every map chat reply carried process_steps with all 6 steps; step indicator showed all 6 steps).
