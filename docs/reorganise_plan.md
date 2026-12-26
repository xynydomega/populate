# Reorganise the Workspace — Build Plan

## Status
- **2026-12-25:** planned. Approved. **Done 2026-12-25:** 96 files moved, 27/27 suites passed before and after.

## Goal
Find any file at a glance. Nothing is deleted.

## Naming
`<code><number>-<simple-name>`, numbered in order of creation.
Codes: BR book reader, AU audio, MM mental map, AI chat and memory.

```text
docs\
  1-book-reader\    BR02-page-numbers_plan.md, BR02-page-numbers_done.md
  2-audio\
  3-mental-map\
  4-ai\
```
Tests: `book-reader\test_br02_page_numbers.py`. A test covering several items takes the first one's number.

## Stays as is
`AGENTS.md`, `CBC PEDIGREE.md`, `CHANGELOG.md`, `README.md`, and all program code (renaming it can break the app).

## Steps
1. Write the full old name → new name table here for the user to check.
2. User commits to Git.
3. Move and rename the documents and tests exactly as listed.
4. Update links in `CBC PEDIGREE.md`, `AGENTS.md` and `run_tests.py`.
5. `CBC PEDIGREE.md`: tree uses the new names, plus a short "what each code file does" list.
6. Log in `CHANGELOG.md`.

## Test
Same test result before and after; no file missing (count matches); no link to an old name.

## Rename table (step 1, for your check)

| Old | New |
|---|---|
| `component build catalouge\Book reader\BOOK-READER.md` | `docs\1-book-reader\BR00-overview_plan.md` |
| `component build catalouge\completed components\book reader\FEATURE-COMPLETED.md` | `docs\1-book-reader\BR00-overview_done.md` |
| `component build catalouge\Book reader\MOVING-OG-BOOK-READER.md` | `docs\1-book-reader\BR01-move-project_plan.md` |
| `component build catalouge\completed components\book reader\B0.md` | `docs\1-book-reader\BR01-move-project_done.md` |
| `component build catalouge\Book reader\Page numbers + real TOC B1.md` | `docs\1-book-reader\BR02-page-numbers_plan.md` |
| `component build catalouge\completed components\book reader\B1.md` | `docs\1-book-reader\BR02-page-numbers_done.md` |
| `component build catalouge\Book reader\Save progress + resume B2.md` | `docs\1-book-reader\BR03-save-resume_plan.md` |
| `component build catalouge\completed components\book reader\B2.md` | `docs\1-book-reader\BR03-save-resume_done.md` |
| `component build catalouge\Book reader\Readable structure B1b.md` | `docs\1-book-reader\BR04-readable-structure_plan.md` |
| `component build catalouge\completed components\book reader\B1b.md` | `docs\1-book-reader\BR04-readable-structure_done.md` |
| `component build catalouge\Book reader\Reading polish B1c.md` | `docs\1-book-reader\BR05-reading-polish_plan.md` |
| `component build catalouge\completed components\book reader\B1c.md` | `docs\1-book-reader\BR05-reading-polish_done.md` |
| `component build catalouge\Book reader\Clean pages + trusted TOC B1d.md` | `docs\1-book-reader\BR06-clean-pages_plan.md` |
| `component build catalouge\completed components\book reader\B1d.md` | `docs\1-book-reader\BR06-clean-pages_done.md` |
| `component build catalouge\Book reader\Layout model B1e.md` | `docs\1-book-reader\BR07-layout-model_plan.md` |
| `component build catalouge\completed components\book reader\B1e.md` | `docs\1-book-reader\BR07-layout-model_done.md` |
| `component build catalouge\Book reader\Search B3.md` | `docs\1-book-reader\BR08-search_plan.md` |
| `component build catalouge\completed components\book reader\B3.md` | `docs\1-book-reader\BR08-search_done.md` |
| `component build catalouge\Book reader\Settings B4.md` | `docs\1-book-reader\BR09-settings_plan.md` |
| `component build catalouge\completed components\book reader\B4.md` | `docs\1-book-reader\BR09-settings_done.md` |
| `component build catalouge\Book reader\Drag-drop B5.md` | `docs\1-book-reader\BR10-drag-drop_plan.md` |
| `component build catalouge\completed components\book reader\B5.md` | `docs\1-book-reader\BR10-drag-drop_done.md` |
| `component build catalouge\Book reader\API cleanup B6.md` | `docs\1-book-reader\BR11-api-cleanup_plan.md` |
| `component build catalouge\completed components\book reader\B6.md` | `docs\1-book-reader\BR11-api-cleanup_done.md` |
| `component build catalouge\Book reader\Tests + deploy B7.md` | `docs\1-book-reader\BR12-tests-deploy_plan.md` |
| `component build catalouge\completed components\book reader\B7.md` | `docs\1-book-reader\BR12-tests-deploy_done.md` |
| `component build catalouge\Book reader\P1 + P2 batch B8-B12.md` | `docs\1-book-reader\BR13-batch-plan_plan.md` |
| `component build catalouge\Book reader\SQLite storage B8.md` | `docs\1-book-reader\BR14-database_plan.md` |
| `component build catalouge\completed components\book reader\B8.md` | `docs\1-book-reader\BR14-database_done.md` |
| `component build catalouge\Book reader\HTML files B9.md` | `docs\1-book-reader\BR15-html-files_plan.md` |
| `component build catalouge\completed components\book reader\B9.md` | `docs\1-book-reader\BR15-html-files_done.md` |
| `component build catalouge\Book reader\OCR scanned PDFs B10.md` | `docs\1-book-reader\BR16-scanned-pdfs_plan.md` |
| `component build catalouge\completed components\book reader\B10.md` | `docs\1-book-reader\BR16-scanned-pdfs_done.md` |
| `component build catalouge\Book reader\Bookmarks highlights B11.md` | `docs\1-book-reader\BR17-bookmarks_plan.md` |
| `component build catalouge\completed components\book reader\B11.md` | `docs\1-book-reader\BR17-bookmarks_done.md` |
| `component build catalouge\Book reader\Phone bottom-bar B12.md` | `docs\1-book-reader\BR18-phone-bar_plan.md` |
| `component build catalouge\completed components\book reader\B12.md` | `docs\1-book-reader\BR18-phone-bar_done.md` |
| `component build catalouge\completed components\book reader\B13.md` | `docs\1-book-reader\BR19-map-overlay_done.md` |
| `book-reader\test_pages.py` | `book-reader\test_br02_page_numbers.py` |
| `book-reader\test_progress.py` | `book-reader\test_br03_save_resume.py` |
| `book-reader\test_search.py` | `book-reader\test_br08_search.py` |
| `book-reader\test_settings.py` | `book-reader\test_br09_settings.py` |
| `book-reader\test_b5.py` | `book-reader\test_br10_drag_drop.py` |
| `book-reader\test_b6.py` | `book-reader\test_br11_api_cleanup.py` |
| `book-reader\test_b8.py` | `book-reader\test_br14_database.py` |
| `book-reader\test_b9.py` | `book-reader\test_br15_html_files.py` |
| `book-reader\test_b10.py` | `book-reader\test_br16_scanned_pdfs.py` |
| `book-reader\test_b11.py` | `book-reader\test_br17_bookmarks.py` |
| `book-reader\test_b12.py` | `book-reader\test_br18_phone_bar.py` |
| `book-reader\test_b13_overlay.py` | `book-reader\test_br19_map_overlay.py` |
| `component build catalouge\text-to-speech\TEXT-TO-SPEECH.md` | `docs\2-audio\AU00-overview_plan.md` |
| `component build catalouge\text-to-speech\Kokoro TTS.md` | `docs\2-audio\AU01-kokoro-voices_plan.md` |
| `component build catalouge\completed components\text-to-speech\Kokoro TTS.md` | `docs\2-audio\AU01-kokoro-voices_done.md` |
| `component build catalouge\text-to-speech\Offline Audio.md` | `docs\2-audio\AU02-offline-audio_plan.md` |
| `book-reader\test_p0_kokoro_tts.py` | `book-reader\test_au01_kokoro_voices.py` |
| `book-reader\test_paradee.py` | `book-reader\test_au02_paradee.py` |
| `book-reader\test_parts.py` | `book-reader\test_au02_parts.py` |
| `book-reader\test_audio_jobs.py` | `book-reader\test_au02_audio_jobs.py` |
| `MENTAL MAP BRIEF.md` | `docs\3-mental-map\MM00-brief.md` |
| `component build catalouge\mental map\MENTAL-MAP.md` | `docs\3-mental-map\MM00-overview_plan.md` |
| `component build catalouge\completed components\mental map\M1-OPEN.md` | `docs\3-mental-map\MM01-open_done.md` |
| `component build catalouge\completed components\mental map\M2-ZOOM.md` | `docs\3-mental-map\MM02-zoom_done.md` |
| `component build catalouge\completed components\mental map\M3-SHELL.md` | `docs\3-mental-map\MM03-menu-shell_done.md` |
| `component build catalouge\completed components\mental map\M4-MANUAL.md` | `docs\3-mental-map\MM04-manual-add_done.md` |
| `book-reader\test_m1_map.py` | `book-reader\test_mm01_map.py` |
| `component build catalouge\local llm\LOCAL-LLM.md` | `docs\4-ai\AI01-local-model_plan.md` |
| `component build catalouge\completed components\local llm\L1.md` | `docs\4-ai\AI01-local-model_done.md` |
| `component build catalouge\completed components\local llm\L2.md` | `docs\4-ai\AI02-map-chat_done.md` |
| `component build catalouge\completed components\local llm\FEATURE-COMPLETED.md` | `docs\4-ai\AI00-local-model-feature_done.md` |
| `book-reader\test_map_chat.py` | `book-reader\test_ai02_map_chat.py` |
| `component build catalouge\local llm\QWEN-MEMORY.md` | `docs\4-ai\AI03-memory_plan.md` |
| `component build catalouge\completed components\local llm\QM1.md` | `docs\4-ai\AI03-note-tree_done.md` |
| `book-reader\test_qm1_notes.py` | `book-reader\test_ai03_note_tree.py` |
| `component build catalouge\local llm\QWEN-CHAT.md` | `docs\4-ai\AI04-chat-room_plan.md` |
| `component build catalouge\completed components\local llm\C1.md` | `docs\4-ai\AI04-chat-room_done.md` |
| `book-reader\test_c1_chat.py` | `book-reader\test_ai04_chat_room.py` |
| `component build catalouge\completed components\local llm\C2.md` | `docs\4-ai\AI05-chat-history_done.md` |
| `book-reader\test_c2_history.py` | `book-reader\test_ai05_chat_history.py` |
| `component build catalouge\completed components\local llm\C2b.md` | `docs\4-ai\AI06-chat-C2b_done.md` |
| `component build catalouge\completed components\local llm\QM2.md` | `docs\4-ai\AI07-memory-harness_done.md` |
| `book-reader\test_qm2_harness.py` | `book-reader\test_ai07_memory_harness.py` |
| `component build catalouge\completed components\local llm\QM3.md` | `docs\4-ai\AI08-session-memory_done.md` |
| `book-reader\test_qm3_session_memory.py` | `book-reader\test_ai08_session_memory.py` |
| `component build catalouge\completed components\local llm\QM3b.md` | `docs\4-ai\AI09-chat-recall_done.md` |
| `book-reader\test_qm3b_conversation_recall.py` | `book-reader\test_ai09_chat_recall.py` |
| `component build catalouge\completed components\local llm\QM4.1.md` | `docs\4-ai\AI13-raw-memory_done.md` |
| `book-reader\test_qm4_raw_memory.py` | `book-reader\test_ai13_raw_memory.py` |
| `component build catalouge\completed components\local llm\QM4.1b.md` | `docs\4-ai\AI14-raw-memory-b_done.md` |
| `completed components\local llm\QM3c.md` | `docs\4-ai\AI10-always-process_done.md` |
| `book-reader\test_qm3c_always_process.py` | `book-reader\test_ai10_always_process.py` |
| `component build catalouge\local llm\groq_migration.md` | `docs\4-ai\AI11-groq_plan.md` |
| `component build catalouge\local llm\SUMMARY.md` | `docs\4-ai\AI11-groq_summary.md` |
| `book-reader\test_groq_cleanup.py` | `book-reader\test_ai11_groq.py` |
| `component build catalouge\local llm\populate memory structure.md` | `docs\4-ai\AI12-memory-structure_plan.md` |
| `component build catalouge\completed components\README.md` | `docs\completed-index.md` |
| `component build catalouge\REORGANIZE.md` | `docs\reorganise_plan.md` |

Not moved: `AGENTS.md``, ``CBC PEDIGREE.md``, ``CHANGELOG.md``, ``book-reader\my populate project convo with chatgpt.md``, ``book-reader\README.md``, ``book-reader\testutil.py``, ``book-reader\test_e2e.py`
