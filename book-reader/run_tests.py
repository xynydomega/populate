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
    "test_pages.py",      # B1/B1b-B1e parsing, pages, layout
    "test_progress.py",   # B2 resume
    "test_search.py",     # B3 search
    "test_settings.py",   # B4 settings
    "test_b5.py",         # B5 upload limit
    "test_b6.py",         # B6 API cleanup
    "test_b8.py",         # B8 SQLite storage
    "test_b9.py",         # B9 HTML files
    "test_b10.py",        # B10 OCR for scanned PDFs
    "test_b11.py",        # B11 Bookmarks + highlights
    "test_b12.py",        # B12 Phone bottom-bar
    "test_p0_kokoro_tts.py", "test_paradee.py", "test_parts.py", "test_audio_jobs.py",  # P0 Kokoro TTS integration
    "test_m1_map.py",     # Mental Map M1
    "test_groq_cleanup.py",  # P0 Groq cleanup + API tests
    "test_map_chat.py",
    "test_b13_overlay.py",  # B13 map overlay in reader
    "test_qm1_notes.py",  # QM1 Qwen note tree
    "test_qm2_harness.py",  # QM2 memory harness (always-on)
    "test_qm3_session_memory.py",  # QM3 session memory tree
    "test_qm3b_conversation_recall.py",  # QM3b conversation recall
    "test_qm3c_always_process.py",  # QM3c always-on 6-step process
    "test_qm4_raw_memory.py",  # QM4.1 append-only raw turn storage
    "test_c1_chat.py",    # C1 Qwen chat page
    "test_c2_history.py",  # C2 chat history + menu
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
