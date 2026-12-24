---
title: Book Reader TTS
emoji: Book
colorFrom: blue
colorTo: indigo
sdk: docker
app_port: 7860
pinned: false
---

# Book Reader

Text-to-speech for your books. Upload EPUB, PDF, DOCX, TXT, or Markdown and listen
with locally hosted Piper voices. Optionally enhance chapters with a local
Gemma model via LM Studio when running on your own machine.

## Run locally

**Easiest:** from the Populate root (`C:\Projects\Populate`), run:

```bash
run
```

This activates `.venv312`, starts the server, and opens http://localhost:7860

**Manual:**

```bash
pip install -r requirements.txt
uvicorn app:app --port 7860
```

Open http://localhost:7860

## Tests

```bash
python run_tests.py        # all unit suites (B1–B6)
python test_e2e.py         # needs a running server on :7860
```

## Deploy

**Hugging Face Spaces (free):** the frontmatter above already targets HF Spaces
(`sdk: docker`, `app_port: 7860`). Push this folder to a new Space and it builds
and runs on CPU for free. First boot downloads Piper voices (~60 MB) into
`voices/`; the layout model lives in `models/` and is included in the repo.

**Docker anywhere:**

```bash
docker build -t book-reader .
docker run -p 7860:7860 book-reader
```

## Limits

- Uploads up to 200 MB (`MAX_UPLOAD_MB` in `app.py`)
- Layout detection can be disabled with `BOOK_READER_LAYOUT=0`
- AI cleanup needs LM Studio on port 1234 (optional)

## Kokoro voices
Needs Python 3.12: `py -3.12 -m venv .venv312`, then `.venv312\Scripts\pip install -r requirements.txt`. Run with `.venv312\Scripts\uvicorn.exe app:app --port 7860`.
