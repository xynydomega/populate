# 🌳 POPULATE — Component Build Catalogue

## 📍 Start here

| | |
|---|---|
| **Last worked on** | 12-25 21:25: QM4.1b built — canned first message removed, chat/session notes excluded from concept search (`harness.py`, `notes.py`, QM3b/QM4 tests) — 🧪 your manual test pending |
| **Next** | 🧪 Manual-test QM4.1b: restart with `run`, new chat — “whats good man” first (expect normal reply, never “chat is empty”), then “hello” (expect normal, no “unverified”) · 🧪 Manual-test QM4.1: ask “What is statistics?” twice + 1 more, check `conversations\<session-id>\turns.jsonl` has 6 lines (1,1,2,2,3,3), restart server, ask once more · Manual-test Qwen Memory QM1‑QM3c in map chat (10 questions covering each phase); Kokoro voice-save bug still open |
| **Waiting on you** | 🧪 Manual-test QM4.1b + QM4.1 (above) · Check the phone bar · decide on the Q2 speed upgrade for cleanup · (then) re-test Kokoro voice saving |
| **Last test result on record** | 27/27 suites passed (2026-12-25 21:25): QM4.1b + QM4.1 + Groq cleanup + QM1-QM3+QM3b+QM3c + map chat + C1 + C2 + B13 |

✅ done  🧪 needs your test  ⏭ next  ⬜ later

**Run the app:** from `C:\Projects\Populate`, type `run` → starts server on :7860


## Pedigree

```text
POPULATE
│
├── BOOK READER ✅
│   ├── FILES        B0 ✅  B5 ✅  B9 ✅  B10 ✅
│   ├── READING      B1 ✅  B1b ✅  B1c ✅  B1d ✅  B1e ✅
│   │                B2 ✅  B3 ✅  B4 ✅  B11 ✅  B12 🧪
│   ├── ENGINE       B6 ✅  B7 ✅  B8 ✅
│   └── OVERLAY      B13 🧪  reader keeps running under the map (built 12-24, not yet tested)
│
├── TEXT-TO-SPEECH
│   ├── KOKORO 🧪        P0 🧪 voice-save bug (12-24)  P1 ⬜  P2 ⬜
│   └── OFFLINE AUDIO    P0 ✅ Paradee  P1 ✅  P2 ✅  P3 ⬜  P4 ⬜
│
├── MENTAL MAP ✅
│   └── M1 ✅  M2 ✅  M3 ✅  M4 ✅   manual tests passed 12-24 · updates later
│
└── LOCAL LLM ✅
    ├── L1 ✅      Groq API (free) — AI cleanup + chat (tested 2026-12-25)
    ├── L1-fix ✅  progress UI "Cleaning N/M" (tested 12-24)
    ├── L2 ✅      map chat + voice + 25-word box (works 12-24 · updates later)
    └── QWEN MEMORY QM1-QM3c ✅  QM4.1 🧪 built 2026-12-25 20:58 · QM4.1b 🧪 built 2026-12-25 21:25 (manual test pending)

📍 last work: QM4.1b built 2026-12-25 21:25 🧪 manual test pending · before that: QM4.1b plan 2026-12-25 21:11, approved 2026-12-25 21:20
```


## Glossary: Book Reader

Code is in `book-reader\`. Run all tests: `python run_tests.py` (from `.venv312`).
"Try it" lines are quick checks; only B12 had a written manual test before.

| ID | What it is | Unit test | Try it |
|---|---|---|---|
| B0 | Project moved into Populate | none | App starts, a book uploads |
| B1 | PDF page numbers and contents list | `test_pages.py` | Chapters show page ranges |
| B1b | Expandable chapter tree, page breaks | `test_pages.py` | Open and close a section |
| B1c | Cleaner paragraphs and headings | `test_pages.py` | No heading glued to text |
| B1d | Removes junk bookmarks and page numbers | `test_pages.py` | No quiz questions as chapters |
| B1e | Vision model strips headers, shows progress | `test_pages.py` | Upload shows % progress |
| B2 | Saves your place, offers resume | `test_progress.py` | Reload, press Resume |
| B3 | Search inside a book | `test_search.py` | Tap a result, it jumps there |
| B4 | Theme, font, speed, voice stick | `test_settings.py` | Change, reload, still set |
| B5 | Drag-drop, shortcuts, 200 MB limit | `test_b5.py` | Drop a file, press Space |
| B6 | Endpoint cleanup | `test_b6.py` | Delete a book |
| B7 | Test runner and deploy files | `run_tests.py` | Docker not yet tried |
| B8 | One database, `books.db` | `test_b8.py` | Restart, books remain |
| B9 | HTML uploads | `test_b9.py` | Upload an `.html` file |
| B10 | Reads scanned PDFs (needs tesseract) | `test_b10.py` | Upload a scan: text or warning |
| B11 | Bookmarks and highlights | `test_b11.py` | Add one, tap to jump |
| B12 | Bottom playback bar on phones | `test_b12.py` | Narrow window: bar works, last line visible |
| B13 ✅ | Map opens as overlay — reader keeps playing/processing underneath | `test_b13_overlay.py` (passed 12-24) | Go to map mid-playback, come back, still playing |

**Restart the server** after parser changes. Older uploads may need re-uploading.


## Glossary: Text-to-Speech

### 🧪 Kokoro voices
Three AI voices: `af_heart`, `am_adam`, `bf_emma`. Needs Python 3.12.

- **P0** (voices work): unit `test_p0_kokoro_tts.py`
- **P0 manual (12-24):** voices play ✅ — but **reload does NOT remember the chosen voice → bug, fix = Kokoro TTS plan item 7**. Piper check still open
- **P1 ⬜** more voices, speed control, audio formats (speed and WAV output already work)
- **P2 ⬜** SSML, streaming, voice fine-tuning
- **Note:** first use downloads voice files. Docker image with torch is untested.

### Offline Audio
Listen at once, while better Kokoro audio is made and saved.

| Phase | What it is | Unit test | Manual |
|---|---|---|---|
| P0 ✅ | Paradee, a faster live voice | `test_paradee.py` | "works excellently" — passed 12-24 |
| P1 ✅ | Splits chapters (max 1,500 words) | `test_parts.py` | none |
| P2 ✅ | Server makes and saves MP3 | `test_audio_jobs.py` | Ask for a part twice: second is reused |
| P3 ⬜ | Phone downloads and plays offline | to write | Aeroplane mode still plays |
| P4 ⬜ | Switch voices at the same sentence | to write | Switch, place is kept |


## Glossary: Mental Map

A zoomable, cloudy map. **Empty by default** — the user populates it over time.
Full plan: `component build catalouge\mental map\MENTAL-MAP.md`

| Phase | What it is | Unit test | Manual |
|---|---|---|---|
| M1 ✅ | Map page, opened from the reader | `test_m1_map.py` (passed) | passed 12-24 — updates later |
| M2 ✅ | Zoom and clouds | `test_m1_map.py` (passed) | passed 12-24 — updates later |
| M3 ✅ | UI shell: hamburger menu, search bar, chat input pill | `test_m1_map.py` (passed) | passed 12-24 — updates later |
| M4 ✅ | Manual population: click to create circle nodes, Topic biggest, Organise placeholder | `test_m1_map.py` (passed) | "perfect for now" — passed 12-24, updates later |


## Glossary: Local LLM

Plan: `component build catalouge\local llm\LOCAL-LLM.md`

| ID | What it is | Unit test | Try it |
|---|---|---|---|
| L1 ✅ | Qwen2.5-Coder served by llama.cpp powers AI cleanup; LM Studio deleted, model copied to `book-reader\models\qwen\` | `test_llama_cleanup.py` (passed 12-24) | manual passed 12-24 — works, but **slow as hell on CPU**; speed upgrade (Q2 quant) offered, undecided |
| L1-fix ✅ | Cleanup as background job: "Cleaning 2/5…", text updates chunk by chunk, no more silent wait | `test_llama_cleanup.py` (passed 12-24) | Button counts up, text fills in as it works |
| L2 ✅ | Map chat pill → Qwen reply in a 25-word scroll window; voice (Kokoro/Paradee) reads it aloud and the box follows the sentence; generation hidden until ready | `test_map_chat.py` (passed 12-24) | Type on the map, hear the reply, watch it scroll |
| L2 build plan | `component build catalouge\local llm\LOCAL-LLM.md` (P1–P3) | — | — |


## ⏭ Next build: Kokoro voice-save bug, then your pick

**Manual test round recorded 12-24:** map chat ✅ · cleanup ✅ (works, slow on CPU) · M1–M4 ✅ "perfect" · Paradee ✅ "excellent" · **Kokoro voice not remembered after reload ❌** · phone bar not checked · B13 overlay not explicitly checked.

1. **🧪 Manual-test QM4.1b normal replies** — built 2026-12-25 21:25, 27/27 suites passed. Restart with `run`, start a brand-new chat, type `whats good man` first (expect normal reply, never “chat is empty”), then `hello` (expect normal, no “unverified” tacked on), then ask the same question twice.
2. **🧪 Manual-test QM4.1 append-only raw turn storage** — built 2026-12-25 20:58, 27/27 suites passed. Ask “What is statistics?” twice + 1 more question, open `book-reader\data\notes\conversations\<session-id>\turns.jsonl` (expect 6 lines, turns 1,1,2,2,3,3), restart server with `run`, ask once more (expect turn 4 appended).
3. **Fix Kokoro voice-save bug** — plan item 7 in `component build catalouge\text-to-speech\Kokoro TTS.md` (save path: `PUT /api/settings` + reader voiceSelect persist flow). Needs your go.
4. **Then your pick:** cleanup speed upgrade (Q2_K quant, ~35% faster, ~900 MB download) · map updates ("needs updating later") · AI Organise (menu placeholder) · server-side map save.
5. **Still pending from you:** 🧪 manual-test QM4.1b · 🧪 manual-test QM4.1 · check the phone bar · re-test Kokoro voice saving after the fix · decide on Q2.

**Still open from Mental Map:** pending topic/child questions in `MENTAL-MAP.md`.

**Paused:** Offline Audio P3 (phone storage, offline play; needs HTTPS) and P4 (voice switching).

**Still to decide:** where the server is hosted · check MP3 plays on your phones.

**Deploy note:** `book-reader\models\paradee` is not in Git or Docker, so add it when deploying.


## Qwen Memory (QM1 built 2026-12-25; QM2 built 2026-12-25 07:45; QM3 built 2026-12-25 07:50; QM3b built 2026-12-25 07:55; QM3c built 2026-12-25 08:35; QM4.1 built 2026-12-25 20:58 🧪 manual test pending; QM4.1b built 2026-12-25 21:25 🧪 manual test pending)

```text
QWEN MEMORY
  QM1 note tree -> QM2 lookup -> QM3 six-step loop -> QM3b conversation recall -> QM3c always-on process + frontend -> QM4.1 append-only raw turns 🧪 built -> QM4.1b normal replies 🧪 built
```

| Phase | What it is | Unit test | Manual |
|---|---|---|---|
| QM1 | Indexed concept notes | test_qm1_notes.py (passed 2026-12-25) | none |
| QM2 ✅ | Memory harness — Qwen answers from matched notes, or own knowledge if none match | test_qm2_harness.py passed 12-25 07:45 | Ask about a noted concept |
| QM3 ✅ | Session memory tree, auto-created notes, formalized reply shown | test_qm3_session_memory.py passed 12-25 07:50 | Chat remembers session |
| QM3b ✅ | Conversation recall — first-message reply, Qwen recalls past turns | test_qm3b_conversation_recall.py passed 12-25 07:55 | Ask about previous turns |
| QM3c ✅ | Always-on 6-step process; frontend shows process_steps in chat | test_qm3c_always_process.py passed 12-25 08:35 | See step indicator under reply |
| QM4.1 🧪 | Append-only raw turn storage (`turns.jsonl`, no overwrites) — built 2026-12-25 20:58 | test_qm4_raw_memory.py passed 2026-12-25 20:58 (27/27 suites) | Ask same question twice; both copies stay in `conversations\<session-id>\turns.jsonl` |
| QM4.1b 🧪 | Normal replies: no canned first message; chat/session notes excluded from concept search — built 2026-12-25 21:25 | test_qm3b_conversation_recall.py + test_qm4_raw_memory.py passed 2026-12-25 21:25 (27/27 suites) | New chat: “whats good man” first → normal reply, never “chat is empty” |

Plan: component build catalouge\local llm\QWEN-MEMORY.md

## Qwen Chat (built 2026-12-25)

| ID | What it is | Unit test | Manual |
|---|---|---|---|
| C1 (needs your test) | Chat page with saved conversations | test_c1_chat.py (passed) | Ask, then say explain that again |
| C2 (needs your test) | Past chats and menu | test_c2_history.py (passed) | Open, rename, delete a chat |
| C2b ✅ | History moves to a left side panel (toggle button) | test_c2_history.py passed 12-25 | Open side panel with 📜 on the chat page |
| C3 | Chat uses memory notes | to write | later |

## 🗓 History (oldest first)

CBC = build plan, CC = completed record. Dates are 2026.
CC shows the recorded completion date. CBC shows the plan's **last edit**, because creation dates could not be read.

| Component | CBC plan | CC record |
|---|---|---|
| B0 Move into Populate | 12-20 | 12-20 |
| B1 Page numbers + contents | 12-21 | 12-21 |
| B1b Readable structure | 12-21 | 12-21 |
| B1c Reading polish | 12-21 | 12-21 |
| B1d Clean pages | 12-21 | 12-21 |
| B1e Layout model | 12-21 | 12-21 |
| B2 Save and resume | 12-21 | 12-21 |
| B3 Search | 12-21 | 12-22 |
| B4 Settings | 12-22 | 12-22 |
| B5 Drag-drop | 12-22 | 12-22 |
| B6 API cleanup | 12-22 | 12-22 |
| B7 Tests + deploy | 12-22 | 12-22 |
| B8 Database | 12-22 | 12-22 |
| B9 HTML files | 12-22 | 12-22 |
| B10 Scanned PDFs | 12-22 | 12-22 |
| B11 Bookmarks | 12-22 | 12-22 |
| B12 Phone bar | 12-23 | 12-23 |
| Book Reader feature complete | n/a | 12-23 |
| Kokoro P0 | 12-23 | 12-23 |
| Offline Audio P0–P2 | 12-23 | in this file |
| Mental Map M1 | 12-23 | 12-23 |
| Mental Map M2 | 12-23 | 12-23 |
| Mental Map M3 | 12-23 | 12-23 |
| Mental Map M4 | 12-23 | 12-23 |
| Local LLM L1 | 12-24 | 12-24 |
| Local LLM L1-fix | 12-24 | — |
| Local LLM L2 chat + voice | 12-24 | 12-24 |
| B13 Reader survives map | 12-24 | 12-24 |
| Speed tuning (llama `-t 3`) + chat reply fix | 12-24 | 12-24 |
| Kokoro voice-save bug | 12-24 reported | — |
| Qwen Memory | 2026-12-25 | QM1: 2026-12-25 · QM2: 2026-12-25 07:45 · QM3: 2026-12-25 07:50 · QM3b: 2026-12-25 07:55 · QM3c: 2026-12-25 08:35 |
| QM4.1 Raw turn storage | 2026-12-25 20:46 planned · Approved 2026-12-25 20:53 | built 2026-12-25 20:58 🧪 manual test pending |
| QM4.1b Normal replies | 2026-12-25 21:11 planned · Approved 2026-12-25 21:20 | built 2026-12-25 21:25 🧪 manual test pending |
| Groq Migration (P0) | 2026-12-25 | done 2026-12-25 10:00 (groq_client.py, call.py, test_groq_cleanup.py; model `openai/gpt-oss-20b`) |
| Qwen Chat C1 | 2026-12-25 | 2026-12-25 |
| Qwen Chat C2 | 2026-12-25 | 2026-12-25 |
| Qwen Chat C2b | 2026-12-25 | 2026-12-25 |

Rules for updating this file are in `AGENTS.md`.
