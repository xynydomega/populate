# AI18 Componentialisation Engine - Build Plan

## Status
- **2026-12-26 15:23:** planned (user discussion). **Not approved to build yet.**
- **2026-12-26 15:26: phase 1 approved by user. Building.**
- **2026-12-26 15:34: 🧪 AI18 phase 1 not yet manually tested by user (unit tests only). Phase 2 approved by user. Building.**
- User decisions: (1) match with **both** exact-normalized and MiniLM similarity — on disagreement, **deterministic exact result wins**; MiniLM is advisory only. (2) Aspects are **nested child notes**; an aspect can itself hold aspects (arbitrary depth).

## Goal
Place extracted concepts into the correct folders: parents before children, existing concepts matched and refined (not duplicated), duplicates prevented, persistence safe.

## Cause
AI17 phase 4 saves a flat note per heading. The same concept under two headings becomes two notes; aspects are fields, not notes; nothing resolves parents or matches across runs beyond exact path.

## Design
Placement extends the AI17 store with a tree-aware placer:
- **Paths:** `[subject, concept, aspect, sub-aspect, ...]`. Concept name from the component group heading (fallback: concept-kind component text). Parent of an aspect is the note whose name matches the component's heading chain; parents are created before children (`notes.save_note` already rejects a child with a missing parent).
- **Matching (both signals, deterministic wins):** exact normalized (case/punctuation-insensitive, slug) match against the existing note index decides placement. MiniLM similarity is computed when `embed` is given and recorded as a `possible_duplicate` hint in the note metadata — it never overrides the exact outcome.
- **Aspects:** aspect-kind components become child notes under their concept; an aspect becomes a parent when later components group under its name (nested chains). Sibling aspects share a parent.
- **Duplicates:** merging (kind + normalized text, every occurrence location) from AI17 stays; refinement updates the existing note in place. Same name under different subjects stays separate (different folders).
- **Persistence:** notes stay `verified: false` (AI output), validated and atomically written by `notes.py`.

## Build Plan (one phase at a time)

| Phase | Steps | Files |
|---|---|---|
| 1 Paths, parents, matching | `place(...)` builds `[subject, concept]` paths; exact-normalized matching against `notes.build_index`; parents created before children; MiniLM hint recorded, never overriding exact | `component_placer.py` (new), `notes.py` (read-only use) |
| 2 Nested aspects | Aspect components become child notes; sibling aspects under one parent; aspect-of-aspect chains by heading/name resolution | `component_placer.py` |
| 3 Refinement + duplicates | Existing concepts refined in place (no duplicate notes); cross-subject same-name kept separate; invalid parents rejected; rerun idempotent | `component_placer.py`, `relationship_store.py` wiring |

Tests: `test_ai18_componentialisation.py` (new), added to `run_tests.py`. If another file needs changing, stop and ask.

## Test
| Phase | Expected |
|---|---|
| 1 | Parent note exists before its child; exact match reuses the existing note; MiniLM hint recorded but exact outcome kept |
| 2 | Multiple sibling aspects under one concept; nested aspect chain saves parent-first |
| 3 | Refining a concept updates it (no second note); same name under two subjects stays separate; invalid parent rejected; rerun changes nothing |

## Manual Testing
Rerun the AI17 unit through `run_unit` with AI18 placement; inspect `data\notes\` folders; spot-check nesting and that rerunning changes nothing.

## User Capabilities
Extracted components land in a clean, nested, deduplicated note tree that grows safely across books and sessions.

## Later
AI19 anchors (trace components to source fragments) build on this placement.

**2026-12-26 15:23:** plan written from user discussion. Awaiting approval to build phase 1.

**2026-12-26 15:31: phase 1 built.** `component_placer.place(...)`: `[subject, concept]` paths; exact normalized matching against `notes.build_index` (subject-scoped) reuses the existing note and keeps its display name; MiniLM similarity recorded as `possible_duplicate` hint only — placement always follows the exact outcome; rerun idempotent (hint preserved). Tests: `test_ai18_componentialisation.py` passed; full suite **32/32**. Record: `AI18-componentialisation-engine_done.md`. Phases 2–3 need approval.

**2026-12-26 18:20: phase 2 built (Claude).** The unfinished code left at 15:54 did not run (indentation cut `place` short) and its test expected a name not in its data; both rewritten. Aspects are child notes; same-named headings nest under them; aspect text over 8 words stays a component. Full suite 32/32. Phase 3 and manual tests pending.

**2026-12-26: phase 3 approved by user. Building.**

**2026-12-26: phase 3 built.** Existing notes are refined, verified notes left alone, AI17's save uses the placer. 32/32 suites passed. Manual test pending.

## Fix for the real run - proposed 2026-12-26, NOT approved
PHY101 Unit 3 stopped at 7 of 41 groups: empty or cut-off JSON replies and a rate limit.
1. `groq_interpreter.py`: ask for JSON with a higher reply limit and low reasoning; retry a bad reply twice, then skip the group and report it; wait when rate limited.
2. `call.py`, `groq_client.py`: pass those settings through, leaving chat unchanged.
3. Tests in `test_ai17_sentence_pipeline.py`: bad reply retried and skipped; rate limit waited out.
4. Rerun Unit 3 into the preview folder.

## Revision 2 of the real-run fix - 2026-12-26, NOT approved (replaces the fix above)
Groq reads the extract through a read-only tool. It is not handed piles.
1. New `extract_tool.py`: `read_extract` returns the next unfinished sentences from the extract, with the one before for meaning. It can read nothing else and cannot write.
2. `groq_interpreter.py`: Groq calls the tool and componentialises each sentence returned. Each small batch is a fresh conversation.
3. Python checks the note folders, skips done sentences and headings, saves results, and records each sentence as done, nothing to take, or not done.
4. Bad reply: retry twice, then leave it not done. Rate limit: wait, then resume.
5. `groq_client.py`, `call.py`: allow tool use and a larger reply limit; chat unchanged.
6. Tests in `test_ai17_sentence_pipeline.py`; rerun Unit 3 into the preview folder.

### Revision of the proposed fix (2026-12-26, NOT approved)
- Python keeps a checklist per sentence (done / nothing to take / not done), checked against the note folders. Only unfinished sentences go to Groq; headings are used as folder names.
- Batches of 25 sentences, answered per sentence, with the previous sentence for context. Halve the batch if a reply is broken.
- Stay under the free per-minute limit; resume from the first unfinished sentence.
