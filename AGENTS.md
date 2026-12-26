# Agent Working Rules — Populate Repository

**Scope:** every AI agent working under `C:\Projects\Populate`, including all subfolders.

**Start here:** read `CBC PEDIGREE.md` (project root) for the layout, last work and next step. Open other files only if the task needs them.

---

## 1. No Unauthorized Code Changes

An agent must **never** add, modify, or delete any file in the codebase without explicit permission from the user.

- If any user message suggests that code needs to be written, edited, or removed, the agent must **first ask for permission** and wait for confirmation before making changes.
- The agent may read, explore, explain, summarize, and plan without permission, but must not write code until authorized.

---

## 2. GitHub Pushes — Agent Never Executes

The user performs all GitHub operations personally.

- If the user says "let's push to GitHub" or similar, the agent must **check git history** (`git log`, `git status`, `git diff`) and may **paste the intended commit message and the full diff into the chat** for review.
- The agent must **never** execute `git add`, `git commit`, `git push`, `git remote add`, `git branch`, or any other Git command that modifies the repository or communicates with a remote.
- The agent must **always include the proposed commit message** in the chat response when discussing a push.
- The user alone runs the push commands locally.

---

## 3. Documentation Files

All of these are kept up to date:

| File | Purpose |
|---|---|
| `CBC PEDIGREE.md` | The whole project at a glance |
| `docs\<feature folder>\<CODE><number>-<name>_plan.md` | Build plan |
| `docs\<feature folder>\<CODE><number>-<name>_done.md` | Completed record |

Folders: `1-book-reader` (BR), `2-audio` (AU), `3-mental-map` (MM), `4-ai` (AI). Use the next free number. Tests: `test_<code><number>_<name>.py`.

Keep this order in `CBC PEDIGREE.md`:

1. Start here: last worked on, next, waiting on the user, last test result
2. Pedigree: feature → component → sub-component
3. Glossary: what each is, unit test, manual check
4. Next build: steps and files
5. History: component, date planned, date completed

Marks: ✅ done, 🧪 needs user test, ⏭ next, ⬜ later. 📍 marks the last work.

Write TL;DR: short, spaced, one or two lines per entry.

---

## 4. Update Order (do it without being asked)

**Before building:**
1. Write or update the build plan file. It has: Status, Build Plan (steps and files), Test, Manual Testing, User Capabilities.
2. Update `CBC PEDIGREE.md`: pedigree, glossary, next build, History.
3. Get the user's approval.

**After each built phase:**
1. Update the build plan status.
2. Write or update the completed record: summary, tests and results, files changed, what the user can do, known limits.
3. Tick the feature build sheet and `docs\completed-index.md`, if present.
4. Add `<CODE>00-..._done.md` when the whole feature is done.
5. Update `CBC PEDIGREE.md`: marks, Start here, 📍, History.

Work is not finished until these files are updated.

---

## 5. Build Practice

- **Plan first.** Present the steps; build only after the user approves.
- Follow the approved steps in order, one phase at a time. Ask before deviating, or if the plan is missing.
- No tests = not complete. Test files are `test_<code><number>_<name>.py` and are added to `book-reader\run_tests.py`.
- If the user asks for something not in the plan, add it to the plan first.

---

## 6. Date Everything *(amended 2026-12-25)*

**Every action must be dated.** Any change to the codebase, docs, tests, config, or system setup must carry its date (repo style: `MM-DD`, full `YYYY-MM-DD` where clarity needs it). Plan dates, build dates, and completion dates must include the time in `HH:MM` (24h) form, e.g. `2026-12-25 14:30`.

- Build plans, completed records, History rows, test results, tuning/benchmark notes → date them when written.
- When an agent reports work done in chat, the summary must include the date and time it was done.
- When an agent amends a rule or process (like this one), record the date and time of the amendment in the same entry.
- Undated work is unfinished work — the docs update is not complete until the date and time are on it.

---

## 7. Change Control *(added 2026-12-25)*

Applies to every agent. No exceptions for "small" fixes.

1. **Plan first, in the build plan file.** Date it and list: numbered steps, the exact files to be changed, and tests.
2. **Wait for approval.** Write "Approved YYYY-MM-DD" in the plan only after the user says so.
3. **Follow the plan to the letter.** No extra features, refactors, renames, new dependencies or edits to unlisted files.
4. **If the plan must change, stop.** Write the change into the plan, dated, and get approval again.
5. **Log it.** Add one line per change to `CHANGELOG.md`: date, agent, plan, files, test result. Newest first. Never edit older lines.
6. **Report** any change you made outside the plan, immediately.

`CHANGELOG.md` is an allowed documentation file, alongside those in section 3.
