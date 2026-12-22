# Agent Working Rules — Populate Repository

**Scope:** These rules apply to every AI agent working with the codebase under `C:\Projects\Populate` (and any subdirectories, including `book-reader` and `component build catalouge`).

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

## 3. Component Build Category Markdown Files

There are two types of markdown component build documents:

| Type | Location | Purpose |
|------|----------|---------|
| **Build Plan** | `component build catalouge\<feature>\` | Documents what is planned and how to implement it step by step. |
| **Completed Component** | `component build catalouge\completed components\<feature>\` | Documents components that have been finished and their tests pass. |

Rules:

- A component is considered complete only when its tests pass and a **Completed Component** `.md` file has been written for it.
- When all components of a feature are done, add `FEATURE-COMPLETED.md` in the same folder.
- The build sheet in the feature folder (e.g. `BOOK-READER.md`) must be ticked to reflect completion status.

---

## 4. Immediate MD Updates After Code Implementation

After any code implementation is finished and verified, the agent must **immediately update** the relevant markdown files:

- Update the **Build Plan** status to reflect completion.
- Write or update the **Completed Component** `.md` file in `completed components\<feature>\`.
- Update the feature build sheet (e.g. `BOOK-READER.md`) tick list.
- Update the master `completed components\README.md` status table if present.

No code change is considered finished until its documentation is updated.

---

## 5. CBC Step-by-Step Implementation

The Component Build Catalogue (CBC) requires **step-by-step implementation plans**.

- Every build plan `.md` must contain ordered, concrete steps.
- The agent must **always stick to the CBC plan** and not deviate without user approval.
- If the plan is incomplete or missing, the agent must ask the user before proceeding.

---

## 6. Always Start from Plan Mode

The agent must **always start from plan mode**, never from build mode.

- Plan mode: read existing MDs, understand the current state, outline the next steps, and present them to the user.
- Build mode: only entered after the user explicitly authorizes implementation of the planned steps.
- The agent must not begin writing code or modifying files until the user has confirmed the plan.

---

## 7. Standardized Component Build Workflow

Every component build must follow a consistent structure with the following required sections in the build plan MD:

### Build Plan MD Structure Requirements

Every component build plan (`component build catalouge\<feature>\<COMPONENT>.md`) **must** contain the following sections (in order):

1. **Status Section** (at top after title):
   - Phase identifier (e.g., "P0", "P1", "P2" or phase name)
   - Prerequisites checklist

2. **Build Plan Section** (step-by-step implementation):
   - Numbered, concrete steps for each component
   - Each step must describe:
     - What file(s) will be modified
     - Specific code changes or functions to add
     - Dependencies to install/update (if any)
   - File modifications table listing all affected files

3. **Test Section**:
   - List of all tests that will be carried out
   - Each test must specify:
     - What functionality it validates
     - Expected results
   - Integration with `run_tests.py`

4. **Manual Testing Instructions Section** (required for comprehensive builds):
   - Prerequisites for manual testing
   - Step-by-step manual testing procedures
   - Numbered manual test cases covering:
     - Voice/listing availability
     - Playback functionality
     - API verification
     - Browser integration
     - Comparison with existing functionality

5. **User Capabilities Section**:
   - Clear statement of what the user can do after implementation
   - User-facing features enabled
   - Any new workflows or interactions added

### Mandatory Build Practice Rules

For every component:

- **Step-by-step execution**: Implementation must follow the build plan order exactly. Do not skip steps or combine steps without user approval.
- **Test coverage**: All planned tests must be written before marking the component complete. No tests = not complete.
- **Documentation parity**: Documentation updates (README, Build Plan status, Completed Component MD) must follow immediately after code verification.
- **Progress tracking**: Build plan status section must be updated after each completed step.
- **Completion validation**: Component is complete only when:
  - All planned tests pass
  - Completed Component MD is written
  - Feature build sheet ticked
  - Master status table updated (if exists)

### Test Files Naming Convention

Test files for components must follow:
- Location: `test_<PHASE>_<COMPONENT>.py` (e.g., `test_p0_kokoro_tts.py`)
- Function naming: test `<feature>` method names aligned with build steps

### Completed Component MD Structure

Each completed component requires a `/completed components/<feature>/<COMPONENT>.md` that includes:
- Implementation summary
- Tests performed and their status
- Files modified
- User capabilities enabled
- Known limitations or notes

---

## Summary

| Rule | Requirement |
|------|-------------|
| 1 | Ask permission before writing any code |
| 2 | Never execute Git/GitHub commands; paste commit + diff in chat only |
| 3 | Maintain Build Plan and Completed Component MDs in the correct locations |
| 4 | Update MDs immediately after code implementation |
| 5 | Follow CBC step-by-step implementation plans |
| 6 | Always begin in plan mode; build mode only on user authorization |
| 7 | Every component build plan must include status, steps, tests, manual testing, and user capabilities sections |
