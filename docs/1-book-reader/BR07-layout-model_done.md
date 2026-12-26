# B1e — Layout model (organizer eye) ✅

**Feature:** Book Reader
**Completed:** 2026-12-21

## What was done
- **`layout.py`** — page region detector: lazy ONNX session for `models\doclayout_yolov8n.onnx` (YOLOv8n, 11 DocLayNet classes, Apache-2.0, 12.3 MB, exported `imgsz=640, nms=True`); `detect()` letterboxes to 640² and returns boxes in original pixel space; `region_for_bbox()` assigns each text line to the smallest region containing its centre; `render_rgb()` rasterizes a pymupdf page at 150 dpi; graceful degradation via `available()` (model missing / import error / `BOOK_READER_LAYOUT=0` → parser runs the exact pre-B1e path)
- **`_page_with_layout`** (`parsers.py`) — extracts a page from `get_text("dict")` lines + per-page detection: lines inside `Page-header`/`Page-footer` regions are dropped (varying running heads the repeated-line strip can't catch); lines inside `Title`/`Section-header` regions are collected as heading candidates
- **`_parse_pdf` integration** — layout path builds page text from surviving lines, passes an optional `progress(done, total)` callback, drops heading candidates that repeat on ≥10% of pages (running heads misclassified as Section-header), and threads `cand_by_page` into the TOC cross-check
- **Synthetic outline fallback** (`_synthetic_entries`) — when the chapter regex finds nothing, visual heading candidates become outline entries (filtered: 3–120 chars, not page-number lines, not junk labels, unique, `MIN_CHAPTER_CHARS` gap between same-level entries; Title→lvl1, Section-header→lvl2; ≥2 required) and run through `_split_by_outline` before chunking
- **TOC cross-check extension** — `_split_by_outline` now also accepts a candidate-region match (`_candidate_has_heading`) when the text match fails; text match remains the primary check (no regression path)
- **Async upload** — `POST /api/books` returns `{id, status:"parsing", pages}` immediately; `_parse_background` parses in a task with per-page progress into `_PARSE_STATUS`; `GET /api/books/{id}/status` reports `{status, page, total, error}`; old statuses pruned after 1 h
- **Frontend progress** — `static\index.html` polls `/status` every 700 ms and shows "Organizing your book… X%" in the empty state (toast when a book is already open)
- **Model selection (step 0 benchmark)** — PP-DocLayoutV4 int8 measured ~1850 ms/page on this CPU (int8 is weight-only; compute stays fp32) → rejected; YOLOv10m@1024 ~3800 ms → rejected; AGPL YOLOv10n@640 was fast (~131 ms) but AGPL → rejected; **vaivTA YOLOv8n@640 (Apache-2.0) = ~125 ms/page with solid quality** → chosen
- **Test infra** — `testutil.py::upload_book()` (post + poll status + fetch summary, works with TestClient and httpx); `test_br02_page_numbers.py`/`test_br03_save_resume.py`/`test_e2e.py` updated to the async contract; 5 new B1e test blocks

## Code
- `book-reader\layout.py` (new) — session, detect, region_for_bbox, render_rgb, off-switch
- `book-reader\parsers.py` — `_page_with_layout`, `_synthetic_entries`, `_candidate_has_heading`, `_parse_pdf` layout path + progress + candidate filter, `_split_by_outline(cand_by_page=…)`, `parse_book(progress=…)`
- `book-reader\app.py` — `_PARSE_STATUS`, `_parse_background`, async `upload_book`, `GET /api/books/{id}/status`
- `book-reader\static\index.html` — upload polling + progress UI
- `book-reader\requirements.txt` — `onnxruntime>=1.17`, `opencv-python-headless>=4.9`
- `book-reader\models\doclayout_yolov8n.onnx` — committed (12.3 MB, SHA256 `415f869a1cc890b19bb75b5309d0986c667c281bbb97332fd082c7982bd725ff`)
- `book-reader\testutil.py` (new), `test_br02_page_numbers.py` (5 new blocks + async API updates), `test_br03_save_resume.py`, `test_e2e.py`

## Verified
- `test_br02_page_numbers.py` → **ALL B1 TESTS PASSED** (incl. region_for_bbox, synthetic entries, candidate cross-check, off-switch, mocked `_page_with_layout`); `test_br03_save_resume.py` → **ALL B2 TESTS PASSED**
- Full-API upload of both real books (background parse + poll):
  - **NOU107**: 17 chapters in **46 s** (272 pp), titles **and** page ranges identical to B1d baseline, −5293 chars of header junk
  - **Gardens**: 32 chapters in **105 s** (594 pp), titles **and** page ranges identical, −197 chars
- Detection quality: Section-header on 7/8 NOU107 chapter-start pages; page headers/footers found where present; Gardens correctly detects none (novel has no running heads)
- Layout off (`BOOK_READER_LAYOUT=0`): chapter output identical to layout-on for both books (17/32), plain-text path preserved

**Plan sheet:** `..\..\docs\1-book-reader\BR07-layout-model_plan.md`

**Note:** server restart required (`parsers.py`/`app.py`/`layout.py`); existing books were NOT re-uploaded — re-upload (or a small re-parse script) picks up layout-on parsing. torch/ultralytics were export-only and are not runtime deps.
