# B5 — Drag-drop, shortcuts, file size limit ✅

**Feature:** Book Reader
**Completed:** 2026-12-22

## What was done
- **Drag-and-drop upload** — full-window drop target; dashed-border overlay ("Drop your book here") appears only while dragging real files (`dataTransfer.types` contains `Files`, so text selections are ignored); drop → same `uploadFile()` path as the file picker
- **Shared upload path** — `fileInput.onchange` and drop both call `uploadFile(file)` (single implementation, size check + async parse polling in one place)
- **File size limit 200 MB** — server reads upload in 1 MB chunks and aborts with `413` the moment the cap is exceeded (oversize file never fully lands in RAM or on disk; book dir only created after the check); client pre-checks `file.size` and toasts without sending
- **Keyboard shortcuts** — one `document.keydown` listener, ignores typing in inputs/selects/contenteditable:
  - `Space` → play/pause (skipped when a button/link is focused so native activation wins; `preventDefault` stops page scroll)
  - `←` / `→` → previous / next chapter
  - `Esc` → close search results panel + blur
- **Order-of-operations fix in `upload_book`** — empty/size checks now happen before `bdir.mkdir()`, so rejected uploads leave no orphan directories (old code created the dir first and had to `rmtree` on empty)

## Code
- `book-reader\static\index.html` — `.drop-overlay` CSS (var-based, light-theme safe) + HTML; `MAX_UPLOAD_BYTES` + `uploadFile()` refactor; dragenter/dragover/dragleave/drop handlers; keydown handler
- `book-reader\app.py` — `MAX_UPLOAD_MB = 200`, chunked read with `413`, validation before mkdir

## Verified
- `test_br10_drag_drop.py` — 413 oversize (no book created), edge-at-limit accepted, empty 400, bad ext 400, normal TXT upload still parses, default cap = 200 MB → **ALL B5 TESTS PASSED**
- `test_br09_settings.py` → **ALL B4 TESTS PASSED**
- `test_br08_search.py` → **ALL B3 TESTS PASSED**
- `test_br03_save_resume.py` → **ALL B2 TESTS PASSED**
- `test_br02_page_numbers.py` → **ALL B1 TESTS PASSED**
- JS brace/paren balance 0; all B5 symbols present

## Plan sheet:
`..\..\docs\1-book-reader\BR10-drag-drop_plan.md`

**Note:** build-sheet B5 said "settings" too — audited: settings fully done in B4, nothing left.

**Next component:** B6 — API cleanup
