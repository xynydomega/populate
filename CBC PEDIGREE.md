# 🌳 POPULATE — Component Build Catalogue

## 📍 Start here

| | |
|---|---|
| **Last worked on** | 📍 2026-12-28 19:45: AI20 stack-engine phase 3 (contradictions + revisions) built — full suite **37/37** passed; AI20 feature complete. |
| **Next** | Your manual test of Play (whole book, pause/resume) · AI17 Unit 3 run with real Groq key (delete stale `ai17_progress.jsonl` first) · AI21 reconstruction on approval · PHY101 Unit 3 manual for AI18/19 |
| **Waiting on you** | Try Play · run AI17 Unit 3 (real Groq) · approve AI21 · Unit 3 manual when ready |
| **Last test result on record** | Full runner **37/37 PASSED** 2026-12-28 19:45 (AI20 Phase 3 complete) · `test_br21_web_audio.py` + browser E2E PASS 15:05 |

✅ done  🧪 needs your test  ⏭ next  ⬜ later

**Run the app:** from `C:\Projects\Populate`, type `run` → starts server on :7860


## Paused (agents skip these)

- BR20 phases 3-6: symbols, pictures, explanations, other formats
- AU02 offline audio phases 3-4: phone storage, voice switching
- AU01 Kokoro extras: more voices, audio formats, SSML, streaming, fine-tuning


## Pedigree

Code = same name on the plan, the record and the test. Folders: `docs\`.

```text
POPULATE
│
├── BR  BOOK READER            docs\1-book-reader
│   ├── Files      BR01 move ✅ · BR10 drag-drop ✅ · BR15 html ✅ · BR16 scanned-pdfs ✅
│   ├── Reading    BR02 page-numbers ✅ · BR04 structure ✅ · BR05 polish ✅
│   │              BR06 clean-pages ✅ · BR07 layout-model ✅
│   ├── Tools      BR03 save-resume ✅ · BR08 search ✅ · BR09 settings ✅ · BR17 bookmarks ✅
│   ├── Engine     BR11 api-cleanup ✅ · BR12 tests-deploy ✅ · BR13 batch-plan ✅ · BR14 database ✅
│   └── Screen     BR18 phone-bar 🧪 · BR19 map-overlay ✅ · BR20 reading-format 🧪
│   └── Paste      BR21 paste-text 🧪 (paste → book → read aloud)
│
├── AU  AUDIO                  docs\2-audio
│   ├── AU01 kokoro-voices 🧪  (voice not remembered)
│   ├── AU02 offline-audio     Paradee ✅ · parts ✅ · save ✅ · phone storage ⬜ · switching ⬜
│   └── AU03 kokoro-saved-audio ✅  (built 2026-12-28 15:50; all tests pass)
│
├── MM  MENTAL MAP             docs\3-mental-map
│   └── MM01 open ✅ · MM02 zoom ✅ · MM03 menu-shell ✅ · MM04 manual-add ✅ · MM05 ai-zoom ✅ (built 2026-12-29 15:55) · MM06 ai-map-gen ✅ (built 2026-12-29 17:05)
│
└── AI  CHAT + MEMORY          docs\4-ai
    ├── Model      AI01 local-model ✅ · AI11 groq ✅ (in use)
    ├── Chat       AI02 map-chat ✅ · AI04 chat-room ✅ · AI05 history 🧪 · AI06 C2b 🧪
    └── Memory     AI03 note-tree ✅ · AI07 harness ✅ · AI08 session ✅ · AI09 recall ✅
                   AI10 always-process ✅ · AI12 structure · AI13 raw-memory ✅ · AI14 raw-memory-b ✅ · AI16 chat-memory ✅ · AI15 raw-recall ✅
                    AI17 sentence-pipeline ✅ (Stage A; B–D skipped) · AI18 plac-engine ✅ (phase 1 built 2026-12-26 15:31; aspects built \& connected 2026-12-29 12:15) · AI20 stack-engine ✅ (phase 1+2+3 built 2026-12-28 19:45) · AI21 reconstruction ✅ (phases 1-3 built 2026-12-29 07:00) · AI22 formalisation ✅ (phases 1-5 built 2026-12-29 08:45) — AI22 feature complete
```


## Code files (in `book-reader\`, names unchanged)

| File | What it does |
|---|---|
| `app.py` | The server and all its addresses |
| `static\index.html` · `map.html` · `chat.html` | Reader · mental map · chat room screens |
| `parsers.py` · `layout.py` | Read uploaded files · read PDF layout |
| `db.py` · `books.db` | Store books |
| `tts.py` · `parts.py` · `audio_jobs.py` | Voices · split chapters · make and save audio |
| `cleanup.py` · `groq_client.py` · `call.py` | Talk to the AI |
| `chats.py` | Save chats |
| `harness.py` · `notes.py` | Six-step loop · memory notes |
| `run_tests.py` · `testutil.py` | Run tests · test helper |

## Glossary: Book Reader

Code is in `book-reader\`. Run all tests: `python run_tests.py` (from `.venv312`).
"Try it" lines are quick checks; only B12 had a written manual test before.

| ID | What it is | Unit test | Try it |
|---|---|---|---|
| BR01 | Project moved into Populate | none | App starts, a book uploads |
| BR02 | PDF page numbers and contents list | `test_br02_page_numbers.py` | Chapters show page ranges |
| BR04 | Expandable chapter tree, page breaks | `test_br02_page_numbers.py` | Open and close a section |
| BR05 | Cleaner paragraphs and headings | `test_br02_page_numbers.py` | No heading glued to text |
| BR06 | Removes junk bookmarks and page numbers | `test_br02_page_numbers.py` | No quiz questions as chapters |
| BR07 | Vision model strips headers, shows progress | `test_br02_page_numbers.py` | Upload shows % progress |
| BR03 | Saves your place, offers resume | `test_br03_save_resume.py` | Reload, press Resume |
| BR08 | Search inside a book | `test_br08_search.py` | Tap a result, it jumps there |
| BR09 | Theme, font, speed, voice stick | `test_br09_settings.py` | Change, reload, still set |
| BR10 | Drag-drop, shortcuts, 200 MB limit | `test_br10_drag_drop.py` | Drop a file, press Space |
| BR11 | Endpoint cleanup | `test_br11_api_cleanup.py` | Delete a book |
| BR12 | Test runner and deploy files | `run_tests.py` | Docker not yet tried |
| BR14 | One database, `books.db` | `test_br14_database.py` | Restart, books remain |
| BR15 | HTML uploads | `test_br15_html_files.py` | Upload an `.html` file |
| BR16 | Reads scanned PDFs (needs tesseract) | `test_br16_scanned_pdfs.py` | Upload a scan: text or warning |
| BR17 | Bookmarks and highlights | `test_br17_bookmarks.py` | Add one, tap to jump |
| BR18 | Bottom playback bar on phones | `test_br18_phone_bar.py` | Narrow window: bar works, last line visible |
| BR19 ✅ | Map opens as overlay — reader keeps playing/processing underneath | `test_br19_map_overlay.py` (passed 12-24) | Go to map mid-playback, come back, still playing |
| BR20 🧪 | Reading format (detour): PDF structure rebuilt as blocks (heading/paragraph/list); screen shows blocks, sentence tap/highlight/read-aloud kept. Phases 3–4 (formulas/tables/figures) proposed 2026-12-26 14:30, not approved | `test_br20_reading_format.py` (passed 2026-12-26 14:15; full suite 31/31) | Re-upload PHY101 (old copies never re-parse): bullets p.5, contents p.3 and numbered items p.7 vertical; headings separate — pages 51–71 too |
| BR21 🧪 | Paste text: button in header/empty state opens a box (title + textarea); text becomes a `.txt` upload, reads aloud with the existing play bar. No server changes. Play fixed 12-28 → Web Audio (autoplay-proof) | `test_br21_paste_text.py` + `test_br21_web_audio.py` (passed 2026-12-28 15:05) | Paste a passage → Add to library → press play; tap a sentence to start there |

**Restart the server** after parser changes. Older uploads may need re-uploading.


## Glossary: Text-to-Speech

### 🧪 Kokoro voices
Three AI voices: `af_heart`, `am_adam`, `bf_emma`. Needs Python 3.12.

- **P0** (voices work): unit `test_au01_kokoro_voices.py`
- **P0 manual (12-24):** voices play ✅ — but **reload does NOT remember the chosen voice → bug, fix = Kokoro TTS plan item 7**. Piper check still open
- **P1 ⬜** more voices, speed control, audio formats (speed and WAV output already work)
- **P2 ⬜** SSML, streaming, voice fine-tuning
- **Note:** first use downloads voice files. Docker image with torch is untested.

### Offline Audio
Listen at once, while better Kokoro audio is made and saved.

| Phase | What it is | Unit test | Manual |
|---|---|---|---|
| P0 ✅ | Paradee, a faster live voice | `test_au02_paradee.py` | "works excellently" — passed 12-24 |
| P1 ✅ | Splits chapters (max 1,500 words) | `test_au02_parts.py` | none |
| P2 ✅ | Server makes and saves MP3 | `test_au02_audio_jobs.py` | Ask for a part twice: second is reused |
| P3 ⬜ | Phone downloads and plays offline | to write | Aeroplane mode still plays |
| P4 ⬜ | Switch voices at the same sentence | to write | Switch, place is kept |


## Glossary: Mental Map

A zoomable, cloudy map. **Empty by default** — the user populates it over time.
Full plan: `docs\3-mental-map\MM00-overview_plan.md`

| Phase | What it is | Unit test | Manual |
|---|---|---|---|
| M1 ✅ | Map page, opened from the reader | `test_mm01_map.py` (passed) | passed 12-24 — updates later |
| M2 ✅ | Zoom and clouds | `test_mm01_map.py` (passed) | passed 12-24 — updates later |
| M3 ✅ | UI shell: hamburger menu, search bar, chat input pill | `test_mm01_map.py` (passed) | passed 12-24 — updates later |
| M4 ✅ | Manual population: click to create circle nodes, Topic biggest, Organise placeholder | `test_mm01_map.py` (passed) | "perfect for now" — passed 12-24, updates later |


## Glossary: Local LLM

Plan: `docs\4-ai\AI01-local-model_plan.md`

| ID | What it is | Unit test | Try it |
|---|---|---|---|
| L1 ✅ | Qwen2.5-Coder served by llama.cpp powers AI cleanup; LM Studio deleted, model copied to `book-reader\models\qwen\` | `test_llama_cleanup.py` (passed 12-24) | manual passed 12-24 — works, but **slow as hell on CPU**; speed upgrade (Q2 quant) offered, undecided |
| L1-fix ✅ | Cleanup as background job: "Cleaning 2/5…", text updates chunk by chunk, no more silent wait | `test_llama_cleanup.py` (passed 12-24) | Button counts up, text fills in as it works |
| L2 ✅ | Map chat pill → Qwen reply in a 25-word scroll window; voice (Kokoro/Paradee) reads it aloud and the box follows the sentence; generation hidden until ready | `test_ai02_map_chat.py` (passed 12-24) | Type on the map, hear the reply, watch it scroll |
| L2 build plan | `docs\4-ai\AI01-local-model_plan.md` (P1–P3) | — | — |


## ⏭ Next: AI17 Groq sentence processing (check memory + batch of 5)

**Kokoro voice-save bug fixed ✅** - preserved voice preference on reload via index.html change.

**Manual test round recorded:** map chat ✅ · cleanup ✅ (works, slow on CPU) · M1–M4 ✅ "perfect" · Paradee ✅ "excellent" · Kokoro voice remembered after reload ✅ · phone bar not checked · B13 overlay not explicitly checked. QM1-QM3c manual passed 2026-12-26 (10 questions in map chat) · QM4.2/AI15 manual passed 2026-12-26 · AI16 manual passed 2026-12-26.

**AI17 Groq sentence processing:** "Check memory folders first, send unfinished to Groq in batches of 5" is **built (2026-12-28 15:25, approved 15:07)** — Python keeps the checklist (`_done_ids` from notes + progress JSONL), Groq only gets what isn't done yet, batches ≤5 from MiniLM groups, progress written only after a successful call (failures retried next run). Full suite **36/36**. 🧪 pending: run Unit 3 with the real Groq key (delete stale `data\ai17_progress.jsonl` first).

0. **🧪 Detour: BR20 phase 2 (screen blocks) + fix** — built 2026-12-26 13:51; fix built 2026-12-26 14:15 (`docs\1-book-reader\BR20-reading-format_plan.md`, record `BR20-reading-format_done.md`): `app.py` chapter API returns `blocks`; `static\index.html` renders blocks as styled containers, sentences stay tappable; `blocks.py` folds lone markers/contents so bullets, numbers and contents list vertically. Tests 31/31. Needs your manual check: re-upload PHY101, view pages 3, 5, 7 (and 51–71)
0b. **Detour paused: BR20 phases 3–4 proposal** — written 2026-12-26 14:30 (formulas garbled, tables flattened, figures missing). Symbols first (10⁵, m₁), then picture cut-outs with "see formula" read-aloud. Not approved; build only on your go
0c. **AI17 complete; Stages B–D skipped (2026-12-26 15:09). Next AI: AI18 componentialisation engine** (place extracted concepts into correct folders; `AI12-memory-structure_plan.md` §AI18). Needs its own plan file + your go before building

0. **🧪 Detour: BR20 phase 2 (screen blocks) + fix** — built 2026-12-26 13:51; fix built 2026-12-26 14:15 (`docs\1-book-reader\BR20-reading-format_plan.md`, record `BR20-reading-format_done.md`): `app.py` chapter API returns `blocks`; `static\index.html` renders blocks as styled containers, sentences stay tappable; `blocks.py` folds lone markers/contents so bullets, numbers and contents list vertically. Tests 31/31. Needs your manual check: re-upload PHY101, view pages 3, 5, 7 (and 51–71)
0b. **Detour paused: BR20 phases 3–4 proposal** — written 2026-12-26 14:30 (formulas garbled, tables flattened, figures missing). Symbols first (10⁵, m₁), then picture cut-outs with "see formula" read-aloud. Not approved; build only on your go
0c. **AI17 complete; Stages B–D skipped (2026-12-26 15:09). Next AI: AI18 componentialisation engine** (place extracted concepts into correct folders; `AI12-memory-structure_plan.md` §AI18). Needs its own plan file + your go before building
1. **✅ QM4.2 / AI15 raw recall** - built 2026-12-25 22:08 in `docs-ai\AI15-raw-recall_plan.md` (harness.py, test_ai15_raw_recall.py, run_tests.py). Recall reads paired turns from the raw log in true order, legacy fallback for old sessions. Manual test passed 2026-12-26 (chat with logged turns; "What was my first question in this chat?" referred to the first logged question).
2. **✅ QM4.1b manual passed 2026-12-25 21:45** — user restarted with `run` and chatted in a new session; replies normal, no canned “chat is empty” text in the new raw log.
3. **✅ QM4.1 manual passed 2026-12-25 21:45** — identical question twice both preserved (turns 5–6); later turns appended in same file after restart sequence (turns 7–8; 16 lines, turns 1–8).
4. **Fix Kokoro voice-save bug** — plan item 7 in `docs\2-audio\AU01-kokoro-voices_plan.md` (save path: `PUT /api/settings` + reader voiceSelect persist flow). Needs your go.
5. **Then your pick:** cleanup speed upgrade (Q2_K quant, ~35% faster, ~900 MB download) · map updates ("needs updating later") · AI Organise (menu placeholder) · server-side map save.
6. **Still pending from you:** · check the phone bar · re-test Kokoro voice saving after the fix · decide on Q2.

**Still open from Mental Map:** pending topic/child questions in `MENTAL-MAP.md`.

**Paused:** Offline Audio P3 (phone storage, offline play; needs HTTPS) and P4 (voice switching). Check the phone bar. Decide on Q2 (cleanup speed/map updates/AI Organise/server-side map save).

**Still to decide:** where the server is hosted · check MP3 plays on your phones.

**Deploy note:** `book-reader\models\paradee` is not in Git or Docker, so add it when deploying.


## Qwen Memory (QM1 built 2026-12-25; QM2 built 2026-12-25 07:45; QM3 built 2026-12-25 07:50; QM3b built 2026-12-25 07:55; QM3c built 2026-12-25 08:35; QM4.1 built 2026-12-25 20:58 · QM4.1b built 2026-12-25 21:25 · both manual passed 2026-12-25 21:45; QM4.2/AI15 built 2026-12-25 22:08 · manual passed 2026-12-26)

```text
QWEN MEMORY
  QM1 note tree -> QM2 lookup -> QM3 six-step loop -> QM3b conversation recall -> QM3c always-on process + frontend -> QM4.1 append-only raw turns ? -> QM4.1b normal replies ? -> QM4.2/AI15 raw recall ✅ (raw recall, 28/28 suites; manual passed 2026-12-26) AI16 chat memory consolidation ? planned + fact/info classification ? planned (revised 4 2026-12-25 23:17)
```

| Phase | What it is | Unit test | Manual |
|---|---|---|---|
| QM1 | Indexed concept notes | test_ai03_note_tree.py (passed 2026-12-25) | Manual passed 2026-12-26 (10-question map chat manual) |
| QM2 ✅ | Memory harness — Qwen answers from matched notes, or own knowledge if none match | test_ai07_memory_harness.py passed 12-25 07:45 | Ask about a noted concept (manual passed 2026-12-26) |
| QM3 ✅ | Session memory tree, auto-created notes, formalized reply shown | test_ai08_session_memory.py passed 12-25 07:50 | Chat remembers session (manual passed 2026-12-26) |
| QM3b ✅ | Conversation recall — first-message reply, Qwen recalls past turns | test_ai09_chat_recall.py passed 12-25 07:55 | Ask about previous turns (manual passed 2026-12-26) |
| QM3c ✅ | Always-on 6-step process; frontend shows process_steps in chat | test_ai10_always_process.py passed 12-25 08:35 | See step indicator under reply (manual passed 2026-12-26) |
| QM4.1 ✅ | Append-only raw turn storage (`turns.jsonl`, no overwrites) — built 2026-12-25 20:58 | test_ai13_raw_memory.py passed 2026-12-25 20:58 (27/27 suites) | Passed 2026-12-25 21:45: identical question twice both preserved (turns 5–6), later turns appended same file |
| QM4.1b ✅ | Normal replies: no canned first message; chat/session notes excluded from concept search — built 2026-12-25 21:25 | test_ai09_chat_recall.py + test_ai13_raw_memory.py passed 2026-12-25 21:25 (27/27 suites) | Passed 2026-12-25 21:45: restarted + new chat replies normal, no canned text in new log |
| QM4.2 / AI15 ✅ | Raw recall: history read pair-by-pair from `turns.jsonl` in chronological order (legacy fallback) - built 2026-12-25 22:08, run_tests.py passes (28 suites) | `test_ai15_raw_recall.py` (passed 2026-12-25 22:08) | In a chat with logged turns, ask "What was my first question?" refers to the first logged question (manual passed 2026-12-26) |

Plans: docs\4-ai\AI03-memory_plan.md (umbrella) · docs\4-ai\AI15-raw-recall_plan.md (QM4.2)

## Qwen Chat (built 2026-12-25)

| ID | What it is | Unit test | Manual |
|---|---|---|---|
| C1 (needs your test) | Chat page with saved conversations | test_ai04_chat_room.py (passed) | Ask, then say explain that again |
| C2 (needs your test) | Past chats and menu | test_ai05_chat_history.py (passed) | Open, rename, delete a chat |
| C2b ✅ | History moves to a left side panel (toggle button) | test_ai05_chat_history.py passed 12-25 | Open side panel with 📜 on the chat page |
| C3 | Chat uses memory notes | to write | later |

## 🗓 History (oldest first)

CBC = build plan, CC = completed record. Dates are 2026.
CC shows the recorded completion date. CBC shows the plan's **last edit**, because creation dates could not be read.

| Component | CBC plan | CC record |
|---|---|---|
| BR01 Move into Populate | 12-20 | 12-20 |
| BR02 Page numbers + contents | 12-21 | 12-21 |
| BR04 Readable structure | 12-21 | 12-21 |
| BR05 Reading polish | 12-21 | 12-21 |
| BR06 Clean pages | 12-21 | 12-21 |
| BR07 Layout model | 12-21 | 12-21 |
| BR03 Save and resume | 12-21 | 12-21 |
| BR08 Search | 12-21 | 12-22 |
| BR09 Settings | 12-22 | 12-22 |
| BR10 Drag-drop | 12-22 | 12-22 |
| BR11 API cleanup | 12-22 | 12-22 |
| BR12 Tests + deploy | 12-22 | 12-22 |
| BR14 Database | 12-22 | 12-22 |
| BR15 HTML files | 12-22 | 12-22 |
| BR16 Scanned PDFs | 12-22 | 12-22 |
| BR17 Bookmarks | 12-22 | 12-22 |
| BR18 Phone bar | 12-23 | 12-23 |
| Book Reader feature complete | n/a | 12-23 |
| Kokoro P0 | 12-23 | 12-23 |
| Offline Audio P0–P2 | 12-23 | in this file |
| Mental Map M1 | 12-23 | 12-23 |
| Mental Map M2 | 12-23 | 12-23 |
| Mental Map M3 | 12-23 | 12-23 |
| Mental Map M4 | 12-23 | 12-23 |
| Mental Map M5 AI Zoom Detail | 2026-12-29 12:40 planned · Approved 2026-12-29 12:40 | built 2026-12-29 15:55 |
| Mental Map M6 AI Map Generation | 2026-12-29 16:30 planned · Approved 2026-12-29 17:02 | built 2026-12-29 17:05 |
| Local LLM L1 | 12-24 | 12-24 |
| Local LLM L1-fix | 12-24 | — |
| Local LLM L2 chat + voice | 12-24 | 12-24 |
| BR19 Reader survives map | 12-24 | 12-24 |
| Speed tuning (llama `-t 3`) + chat reply fix | 12-24 | 12-24 |
| Kokoro voice-save bug | 12-24 reported | — |
| Qwen Memory | 2026-12-25 | QM1: 2026-12-25 · QM2: 2026-12-25 07:45 · QM3: 2026-12-25 07:50 · QM3b: 2026-12-25 07:55 · QM3c: 2026-12-25 08:35 · QM1-QM3c + AI15 manual passed 2026-12-26 |
| QM4.1 Raw turn storage | 2026-12-25 20:46 planned · Approved 2026-12-25 20:53 | built 2026-12-25 20:58 · manual passed 2026-12-25 21:45 |
| QM4.1b Normal replies | 2026-12-25 21:11 planned · Approved 2026-12-25 21:20 | built 2026-12-25 21:25 · manual passed 2026-12-25 21:45 |
| QM4.2 / AI15 Raw recall ✅ built 2026-12-25 22:08 (test_ai15_raw_recall.py; manual passed 2026-12-26) |
| Groq Migration (P0) | 2026-12-25 | done 2026-12-25 10:00 (groq_client.py, call.py, test_ai11_groq.py; model `openai/gpt-oss-20b`) |
| Qwen Chat C1 | 2026-12-25 | 2026-12-25 |
| Qwen Chat C2 | 2026-12-25 | 2026-12-25 |
| Qwen Chat C2b | 2026-12-25 | 2026-12-25 |
| AI17 sentence pipeline phase 3 (Groq) | 2026-12-25 planned · Approved 2026-12-26 14:37 | built 2026-12-26 14:41 (31/31 suites) 🧪 |
| AI17 sentence pipeline phase 4 (check + save) | 2026-12-25 planned · Approved 2026-12-26 14:46 | built 2026-12-26 14:50 🧪 |
| AI17 sentence pipeline phase 5 (refine) | Approved 2026-12-26 14:58 | built 2026-12-26 15:02 🧪 (Stage A complete) |
| AI17 Stages B–D skipped → AI18 | 2026-12-26 15:09 decision | AI17 feature complete (Stage A) 🧪 |
| AI18 plac-engine phase 1 | 2026-12-26 15:23 planned · Approved 15:26 | built 2026-12-26 15:31 (32/32 suites) |
| AI18 aspects connected to pipeline | 2026-12-29 12:15 planned · Approved 2026-12-29 12:10 | aspects built under phy101 concepts; stack_engine + reconstruction_engine + formalisation_engine updated (2026-12-29 12:15) |
| BR20 Reading format (detour) | 2026-12-25 planned · Approved 2026-12-26 13:45; fix approved 14:08 | phase 1 built 2026-12-25; phase 2 built 2026-12-26 13:51; fix built 14:15 🧪 |
| BR20 formulas/tables proposal (phases 3–4) | 2026-12-26 14:30 proposed | not built (detour paused) |
| AI17 componentialise fix (memory-check + batch-of-5) | 2026-12-28 12:06 planned · Approved 2026-12-28 15:07 | built 2026-12-28 15:25 (36/36 suites, FAIL cleared) 🧪 |
| AI20 stack-engine phase 3 (contradictions + revisions) | 2026-12-27 21:33 planned · Approved 2026-12-27 21:39 | phase 1 built 2026-12-27 21:45 · phase 2 built 2026-12-28 15:52 · phase 3 built 2026-12-28 19:45 · full suite **37/37** PASSED ✅ |
| AI21 reconstruction engine plan | 2026-12-29 05:58 planned · Approved 2026-12-29 06:25 | phases 1-3 built 2026-12-29 06:45+06:55+07:00 |
| AI22 formalisation engine plan | 2026-12-29 07:49 planned · Approved 2026-12-29 07:53 | phases 1-5 built 2026-12-29 07:55+08:10+08:15+08:26+08:45 — AI22 feature complete |
| BR21 Paste text | 2026-12-28 12:19 planned · Approved 12:21 | built 2026-12-28 12:30 🧪 · Web Audio play fix built 15:05 🧪 |
| AU03 Kokoro saved audio | 2026-12-28 15:05 planned · Approved 15:05 | built 2026-12-28 15:50 · 37/37 suites passed ✅ |

Rules for updating this file are in `AGENTS.md`.

<!-- POPULATE-CHECKPOINT-AI20 -->

## Current Project Checkpoint

**Synchronized:** 2026-12-28 20:31

### Last verified implementation

AI20 Phase 3 — stack-engine contradictions + revisions.

Built: 2026-12-28 19:45.

Latest full-suite result on source record:
37/37 PASSED — 2026-12-28 19:45.

### Immediate next implementation

AI21 reconstruction — complete (phases 1-3 built 2026-12-29 07:00). Next: AI22 Formalisation Engine.

### Manual verification queue

- BR21 Play: whole book and pause/resume.
- AI17 Unit 3 real Groq run.
- AI18/AI19 PHY101 Unit 3 placement and anchors.

### After AI20

AI21 — reconstruction from the stack.
AI22 — formalisation.

### Paused — unchanged

- BR20 phases 3–6.
- AU02 phases 3–4.
- AU01 Kokoro extras.

### Documentation source

Populate_Source.pdf:
- AGENTS.md documentation rules.
- CBC PEDIGREE.md.
- CHANGELOG.md.
- AI20 plan.
- AI20 roadmap.
- AI20 completed record.

### Test honesty

37/37 is the latest result recorded in the supplied
source baseline. It is not a newly executed test result
from this documentation synchronization.
