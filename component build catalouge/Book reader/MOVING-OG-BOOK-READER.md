# Moving OG Book Reader — Migration Log (B0)

**From:** `C:\Users\XYNYDOMEGA\book-reader` (the original)
**To:** `C:\Projects\Populate\book-reader`
**Status:** ✅ DONE — verified working

---

## What moved

- `app.py`, `parsers.py`, `tts.py`, `cleanup.py`
- `static\index.html` (the UI)
- `test_e2e.py`, `requirements.txt`, `Dockerfile`, `README.md`, `.gitignore`

## What stayed behind (on purpose)

- `voices\` → re-downloaded automatically on first run ✅ (confirmed: 2 × 60.3MB)
- `books\` old uploads → started clean (only a test `sample.txt` now)
- `.venv`, `__pycache__` → rebuilt fresh in Populate

---

## Setup done in Populate

- Fresh `.venv` + `pip install -r requirements.txt` (fastapi, pymupdf, ebooklib, python-docx, piper-tts…)
- First boot pulled both voices from HuggingFace by itself

## Verification — ALL PASSED

- Upload → 2 chapters split correctly
- Chapter fetch → sentences correct
- TTS voice 1 (lessac) → valid WAV (RIFF)
- TTS voice 2 (amy) @1.3× speed → valid WAV
- List books → delete book → OK
- Test server stopped after run

---

## How to run the moved version

```powershell
cd C:\Projects\Populate\book-reader
.\.venv\Scripts\Activate.ps1
uvicorn app:app --port 7861
```

Open **http://localhost:7861**

---

## Notes

- OG project untouched — kept as backup
- `test_e2e.py` targets port 7860 with `books/sample.txt` fixture (adjust port if needed)
- Next: **B1 — PDF page numbers + real TOC**
