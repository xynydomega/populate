# Offline Audio — Build Plan

## Status
- **Phase:** P0 done: Paradee faster than Piper, added as voice paradee-heart (12/12 suites pass). Manual test pending. P1 done: parts.py splits chapters into parts (13/13 suites pass). P2 done: audio_jobs.py generates and saves MP3 (14/14 suites pass). State is kept in files, not db.py. P3 not started.
- **Prerequisites:**
  - [x] Kokoro works in `.venv312` (automated tests)
  - [ ] User has listened to Kokoro
  - [x] User approves this plan

## Goal
Listen at once with a live voice. Kokoro audio is generated in the background, saved on the user's phone, and can be switched to when ready.

## Build Plan
Each phase stops for testing and approval.

- **P0: Paradee test.** Download the int8 model and config (about 9 MB) from `suryatmodulus/Paradee-8M-v1.1`. Time it against Piper and save a sample to hear. No app changes. If it is too slow or sounds poor, Piper stays the live voice.
- **P1: Parts.** Split by chapter; split chapters over 1,500 words at sentence ends.
- **P2: Generate and save.** Background queue, one part at a time, current part first. Save compressed audio and sentence timings on the server. Reuse it for users with access to that book. Resume after a restart.
- **P3: Phone storage.** Download finished parts into browser storage, play offline, show size, allow delete and re-download.
- **P4: Voice switching.** Switch between live and saved voices at the same sentence.

| File | Change | Phase |
|---|---|---|
| `tts_paradee_trial.py` (new) | timing test | P0 |
| `parts.py` (new) | chapter and part splitting | P1 |
| `audio_jobs.py` (new), `app.py`, `db.py` | queue, storage, endpoints | P2 |
| `static\index.html`, service worker (new) | download, offline, switching | P3, P4 |

## Test
| Phase | Expected |
|---|---|
| P0 | Paradee generates faster than playback; time compared with Piper |
| P1 | No text lost or repeated; no part over 1,500 words |
| P2 | Saved part plays; a repeat request does not regenerate |
| P3 | Plays in aeroplane mode |
| P4 | Switching keeps the sentence position |
| All | `run_tests.py` passes |

## Manual Testing Instructions
Prerequisite: the app running from `.venv312`; a phone that can reach it over HTTPS (offline storage needs HTTPS).
1. Open a chapter and press Play: audio starts with the live voice.
2. Request a Kokoro voice: progress is shown.
3. When ready, switch: same sentence, new voice.
4. API: request the same part twice: the second returns saved audio.
5. Browser: reload, turn on aeroplane mode: the saved part plays.
6. Compare: switch back to the live voice.

## User Capabilities
Listen immediately, then keep better audio offline, part by part, and switch voices.

## Open Decisions
- Where the server will be hosted (affects generation speed and whether saved audio survives restarts).
- Audio format (Opus or MP3), checked on the target phones.

## Note
Paradee files live in book-reader\models\paradee (ignored by Git and Docker); a deployment must add them.




