# 🌳 POPULATE — Component Build Catalogue

## 📍 Start here

| | |
|---|---|
| **Last worked on** | 📍 12-24: manual test round recorded — chat ✅ · cleanup ✅ (slow) · M1–M4 ✅ · Paradee ✅ · **Kokoro voice-save bug found** · phone bar unchecked |
| **Next** | Fix Kokoro voice-save bug (plan item 7 in `Kokoro TTS.md`) → then your pick: cleanup speed upgrade (Q2 quant) or map updates |
| **Waiting on you** | Check the phone bar · decide on the Q2 speed upgrade for cleanup · (then) re-test Kokoro voice saving |
| **Last test result on record** | 19/19 suites passed, 2026-12-24 · manual: 12-24 (see above) |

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
    ├── L1 ✅      Qwen on llama.cpp — AI cleanup works (CPU-slow, tested 12-24)
    ├── L1-fix ✅  progress UI "Cleaning N/M" (tested 12-24)
    └── L2 ✅      map chat + voice + 25-word box (works 12-24 · updates later)

📍 last work: manual test round recorded + Kokoro voice-save bug found (12-24)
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

1. **Fix Kokoro voice-save bug** — plan item 7 in `component build catalouge\text-to-speech\Kokoro TTS.md` (save path: `PUT /api/settings` + reader voiceSelect persist flow). Needs your go.
2. **Then your pick:** cleanup speed upgrade (Q2_K quant, ~35% faster, ~900 MB download) · map updates ("needs updating later") · AI Organise (menu placeholder) · server-side map save.
3. **Still pending from you:** check the phone bar · re-test Kokoro voice saving after the fix · decide on Q2.

**Still open from Mental Map:** pending topic/child questions in `MENTAL-MAP.md`.

**Paused:** Offline Audio P3 (phone storage, offline play; needs HTTPS) and P4 (voice switching).

**Still to decide:** where the server is hosted · check MP3 plays on your phones.

**Deploy note:** `book-reader\models\paradee` is not in Git or Docker, so add it when deploying.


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

Rules for updating this file are in `AGENTS.md`.
