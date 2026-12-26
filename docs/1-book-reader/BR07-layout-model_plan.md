# Layout model (organizer eye) — B1e

**Feature:** Book Reader · **Part of:** C.B.C → `Book reader`
**Status:** ✅ done — tests passed (`test_br02_page_numbers.py` + `test_br03_save_resume.py`), real books verified: NOU107 17 ch / Gardens 32 ch identical to baseline, headers stripped, ~150 ms/page
**Type:** new component (user: "the small ml model that helps use organize the book")

---

## What it is

A tiny vision model that **looks at each rendered page** and labels the regions (header, footer, title, section header, text, table…). The parser uses those labels to:

1. **Strip running headers/footers by sight** — lines inside `Page-header`/`Page-footer` regions are dropped, even when the text varies per page (the B1d repeated-line strip only catches text that repeats ≥25% of pages)
2. **Harvest heading candidates** — lines inside `Title`/`Section-header` regions become outline entries for books **without** an embedded TOC (fallback-A middle tier between the chapter regex and dumb chunking)
3. **Cross-check TOC boundaries** — a lvl ≥2 TOC entry whose text check fails can still be verified by a visual heading region on that page

## What it does

1. **`layout.py`** — lazy ONNX session (`models/doclayout_yolov8n.onnx`, 12.3 MB, SHA256 `415f869a…d725ff`), `detect()` (letterbox → 640² → NMS output → un-letterbox), `region_for_bbox()` (smallest region containing the line centre), `render_rgb()`. Graceful degradation: model missing / import error / `BOOK_READER_LAYOUT=0` → `available()` False → parser runs the exact pre-B1e plain-text path
2. **`_page_with_layout`** (`parsers.py`) — `page.get_text("dict")` lines + per-page `detect()`; drops junk-region lines, collects heading lines; returns cleaned page text + `(text, class)` candidates
3. **`_parse_pdf`** — when layout available: render+detect per page (progress callback reports `done/total`); after the B1d strips: drop heading candidates that repeat on ≥10% of pages (running heads misclassified as Section-header); TOC path gets `cand_by_page` for the cross-check; if the chapter-regex fallback finds nothing, **synthetic outline** from filtered candidates runs through `_split_by_outline` before chunking
4. **`_synthetic_entries`** — filters: length 3–120, not a page-number line, not a junk label, unique normalized text, min `MIN_CHAPTER_CHARS` gap between same-or-higher-level entries (anti micro-chapter); `Title`→lvl1, `Section-header`→lvl2; needs ≥2 survivors
5. **Async upload** — `POST /api/books` returns `{id, status: "parsing", pages}` immediately; background task parses with progress; `GET /api/books/{id}/status` → `{status, page, total, error}`; frontend polls and shows **"Organizing your book… X%"**

## Model choice (step 0 benchmark drove it)

| Candidate | ms/page (i7-4600U) | License | Verdict |
|-----------|--------------------|---------|---------|
| PP-DocLayoutV4 int8 | ~1850 (compute stays fp32) | Apache-2.0 | too slow (11 min/300 pp) |
| YOLOv10m DocStructBench@1024 | ~3800 | Apache-2.0 | too slow |
| YOLOv10b DocLayNet@640 | ~965 | AGPL weights | too slow + AGPL |
| YOLOv10n DocLayNet@640 | ~131 | **AGPL** | fast but AGPL |
| **YOLOv8n DocLayNet@640 (vaivTA)** | **~125** | **Apache-2.0** | **chosen** |

Chosen: **`yolov8n_vaivTA_640.onnx`** — YOLOv8n, 11 DocLayNet classes, trained@640, exported with embedded NMS (`imgsz=640, nms=True, simplify=True`), 12.3 MB, Apache-2.0. Quality on real books: Section-header on 7/8 NOU107 chapter starts; page headers/footers detected where present; Gardens (novel, no running heads) correctly detects none.

## Steps

| # | Step | Where |
|---|------|-------|
| 0 | Speed benchmark (PP-DocLayoutV4 → YOLO family sweep) | venv |
| 1 | Deps `onnxruntime` + `opencv-python-headless` in requirements; model file + SHA | `requirements.txt`, `models\` |
| 2 | `layout.py` (session, detect, region_for_bbox, render_rgb, off-switch) | `book-reader` |
| 3 | `_page_with_layout` + `_parse_pdf` integration (dict lines, regions, progress kwarg) | `parsers.py` |
| 4 | Junk-region line drop (headers/footers) + repeated-candidate filter | `parsers.py` |
| 5 | Heading candidates → `_synthetic_entries` fallback + `cand_by_page` cross-check | `parsers.py` |
| 6 | Background parse + `_PARSE_STATUS` + `GET …/status` | `app.py` |
| 7 | Frontend poll + "Organizing your book… X%" | `static\index.html` |
| 8 | Verify real books vs baseline (titles + pages) | NOU107, Gardens |
| 9 | Tests: region/synthetic/cross-check/off-switch/mocked `_page_with_layout`; all suites green | `test_br02_page_numbers.py`, `testutil.py` |
| 10 | This sheet + C.C + build sheet tick + README | C.C |

---

## Outcome when successful

1. NOU107: **17 chapters, titles + page ranges byte-identical to B1d baseline**, −5293 chars of running-header junk; Gardens: **32 chapters identical**, −197 chars
2. ~150 ms/page → 272-page book ≈ 46 s, 300-page book ≈ 50 s (inside the promised 1–2 min with progress UI)
3. Layout off (`BOOK_READER_LAYOUT=0` or model removed) = exact pre-B1e behaviour
4. All B1/B2 tests pass, including new B1e blocks

## Notes

- **Server restart required** (`parsers.py`, `app.py`, `layout.py` are new/changed); `index.html` is static (instant)
- torch/ultralytics were installed only to export the ONNX and are **not** runtime deps — not in `requirements.txt`
- Model is committed in `models\` (12.3 MB); Dockerfile `COPY . .` includes it
- Known limits: OCR for scanned PDFs still absent; reading-order column re-sorting not done (phase 2); Gardens parse is ~105 s (594 pp — bigger than the target book size)
