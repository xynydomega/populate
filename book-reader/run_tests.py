"""Run all unit test suites (B1-B7) in build order.

Usage:  python run_tests.py
Stops on the first failure.

test_e2e.py is NOT included — it needs a live server:
    uvicorn app:app --port 7860
    python test_e2e.py
"""

import subprocess
import sys

SUITES = [
    "test_br02_page_numbers.py",      # B1/B1b-B1e parsing, pages, layout
    "test_br03_save_resume.py",   # B2 resume
    "test_br08_search.py",     # B3 search
    "test_br09_settings.py",   # B4 settings
    "test_br10_drag_drop.py",         # B5 upload limit
    "test_br11_api_cleanup.py",         # B6 API cleanup
    "test_br14_database.py",         # B8 SQLite storage
    "test_br15_html_files.py",         # B9 HTML files
    "test_br16_scanned_pdfs.py",        # B10 OCR for scanned PDFs
    "test_br17_bookmarks.py",        # B11 Bookmarks + highlights
    "test_br18_phone_bar.py",        # B12 Phone bottom-bar
    "test_au01_kokoro_voices.py", "test_au02_paradee.py", "test_au02_parts.py", "test_au02_audio_jobs.py", "test_au03_kokoro_saved_audio.py",  # P0 Kokoro TTS integration
    "test_mm01_map.py",     # Mental Map M1
    "test_mm02_zoom_detail.py",  # Mental Map M5 zoom detail + AI stack integration
    "test_mm03_ai_map_gen.py",   # Mental Map M6 AI generate map from source
    "test_ai11_groq.py",  # P0 Groq cleanup + API tests
    "test_ai02_map_chat.py",
    "test_br19_map_overlay.py",  # B13 map overlay in reader
    "test_ai03_note_tree.py",  # QM1 Qwen note tree
    "test_ai07_memory_harness.py",  # QM2 memory harness (always-on)
    "test_ai08_session_memory.py",  # QM3 session memory tree
    "test_ai09_chat_recall.py",  # QM3b conversation recall
    "test_ai10_always_process.py",  # QM3c always-on 6-step process
    "test_ai13_raw_memory.py",  # QM4.1 append-only raw turn storage
    "test_ai15_raw_recall.py",  # QM4.2/AI15 recall from raw turns
    "test_ai04_chat_room.py",    # C1 Qwen chat page
    "test_ai05_chat_history.py",  # C2 chat history + menu
    "test_ai16_chat_memory.py",  # AI16 chat memory
    "test_ai19_anchors.py",  # AI19 anchors (source traceability)
    "test_ai20_stack.py",  # AI20 stack engine phase 1
    "test_ai21_reconstruct.py",  # AI21 reconstruction engine phase 1
    "test_ai22_formalise.py",  # AI22 formalisation engine phase 1
    "test_ai17_sentence_pipeline.py",  # AI17 phases 1-5
    "test_ai18_componentialisation.py",  # AI18 componentialisation engine
    "test_br20_reading_format.py",  # BR20 reading format
    "test_br21_paste_text.py",  # BR21 paste text
    "test_br21_web_audio.py",  # BR21 Web Audio playback fix
]

failed = []
for suite in SUITES:
    print(f"\n=== {suite} ===", flush=True)
    r = subprocess.run([sys.executable, suite])
    if r.returncode != 0:
        failed.append(suite)
        print(f"FAILED: {suite}", flush=True)
        break

if failed:
    print(f"\nRUNNER FAILED at {failed[0]}", flush=True)
    sys.exit(1)
print(f"\nALL {len(SUITES)} SUITES PASSED", flush=True)
