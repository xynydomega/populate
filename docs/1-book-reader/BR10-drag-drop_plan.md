# B5 — Drag-drop, shortcuts, file size limit

**Part of:** Book Reader build sheet → B5
**Date:** 2026-12-22

## Scope (build sheet P1)

Build-sheet B5 says "Drag-drop, shortcuts, settings" — **settings already done in B4** (audit: theme/font/size/family/speed/voice all persist to server). So B5 = remaining two + file size limit.

| Item | Status |
|------|--------|
| Drag-and-drop upload | build |
| File size limit | build |
| Keyboard shortcuts | build |
| Settings | done in B4 — skip |

## Design

### 1. Drag-and-drop upload
- Full-window drop target: `dragenter`/`dragover`/`drop` on `window`
- Visual overlay while dragging (`.drop-overlay`, dashed border, "Drop to upload") — CSS vars so it works in light theme
- `drop` → take `dataTransfer.files[0]` → same validation + upload path as the file picker
- Guard: ignore drags of non-file payloads (text selections) via `dataTransfer.types.includes("Files")`
- Mobile: no change — file picker button stays the primary path

### 2. File size limit
- **Server:** `MAX_UPLOAD_MB = 200` in `app.py`; check `len(content)` after read → `HTTPException(413, ...)` before writing book dir (check before `bdir.mkdir()`… actually content is read after mkdir — reorder: read + size-check first, then mkdir)
- **Client:** pre-check `file.size` before FormData → toast error, no request
- Extension whitelist already exists (`.epub .pdf .docx .txt .md .markdown`)

### 3. Keyboard shortcuts
Single `document.keydown` listener, **skip when typing** (`INPUT`/`TEXTAREA`/`SELECT`/contenteditable) and when a modal is open:

| Key | Action |
|-----|--------|
| `Space` | Play / pause (same as playBtn) |
| `ArrowLeft` | Previous chapter (same as prevBtn) |
| `ArrowRight` | Next chapter (same as nextBtn) |
| `Escape` | Close search results panel |

- `preventDefault()` on Space so page doesn't scroll
- All handlers reuse existing functions/handlers — no duplicate logic

## Files
- `book-reader/static/index.html` — drop overlay CSS + HTML, `uploadFile(file)` refactor (shared by picker + drop), size pre-check, keydown handler
- `book-reader/app.py` — `MAX_UPLOAD_MB` check → 413
- `book-reader/test_br10_drag_drop.py` — size limit (413), too-large rejected before parse, normal upload still works, unsupported ext still 400

## Tests
- `test_br10_drag_drop.py`: oversize → 413; normal TXT upload → ready; bad ext → 400; empty → 400
- Run: `test_br10_drag_drop.py` + `test_br09_settings.py` + `test_br08_search.py` + `test_br03_save_resume.py` (+ `test_br02_page_numbers.py` if time)

## Out of scope
- Settings (B4), API cleanup (B6), deploy (B7)
