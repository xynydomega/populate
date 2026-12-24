# Book Reader — Build Sheet

**Part of:** Populate → C.B.C
**Continues from:** the old `book-reader` project
**Split note:** This sheet covers the READER only. Sound has its own sheet.
**Completed components:** logged in `..\completed components\book reader\` (C.C) — add a file there every time a component here passes its tests; when all components are done, add `FEATURE-COMPLETED.md` and proceed to the next feature.

---

## What this component is

A reader for text files — PDF, EPUB, DOCX, TXT, Markdown.
Built to be easy for **people** to read and easy for **machines** to use.

---

## The parts of a good reader

1. **Upload** — add a file, check it's valid, keep it
2. **Extract** — turn the file into clean text with chapters + page numbers
3. **Library** — list of your files, remembers where you stopped
4. **View** — the reading screen: chapters, font, theme, page number
5. **Search** — find a word, jump to it
6. **Controls** — play bar, progress, current-position marker¹
7. **Settings** — your choices stick after reload
8. **API** — endpoints the screen talks to
9. **Storage** — one database for everything (fast, queryable)
10. **Deploy** — runs free on the web

¹ the only touch-point with the sound component

---

## What we already have ✅

- Upload + parse: **PDF, EPUB, DOCX, TXT, Markdown**
- Chapter detection (headings) + auto-chunks if no headings
- Text cleanup (stray spaces, weird characters)
- API: upload, list, open chapter, delete
- Screen: chapter list, read text, click a sentence to jump
- Dark theme, works on small screens
- Sentence splitter (knows "Mr." isn't the end)
- Docker file (ready to deploy)
- **B1 ✅** — PDF page numbers (chapter range + current sentence page) + real TOC from the PDF's embedded outline (falls back to heading detection)
- **B1b ✅** — Readable structure: text quality, finest-TOC chapter split, expandable sidebar tree, inline page breaks, resume hardening
- **B1c ✅** — Reading polish: adaptive outline split (no mega-chapters, no crumb chapters), heading lines stripped from body, hardened header strip, paragraph-first sentence splitting, bullet/hyphen fixes
- **B1d ✅** — Clean pages + trusted TOC: junk bookmarks (quiz questions/labels) filtered, boundaries cross-checked against page text, page numbers/running headers stripped from text
- **B1e ✅** — Layout model (organizer eye): per-page vision model strips running headers/footers by sight, harvests heading candidates for TOC-less books, cross-checks TOC boundaries; async upload with "Organizing your book… X%" progress (~150 ms/page, Apache-2.0 YOLOv8n)
- **B2 ✅** — Save progress + resume: auto-saves chapter/sentence position, "Resume where you left off?" prompt (Resume / Start over), `— Ch. 3 · 42%` hint in the book selector
- **B3 ✅** — Search: 🔍 in toolbar opens a panel over the reading area (sidebar stays), live case-insensitive search across all chapters, tappable result rows (title + snippet + page), tap jumps to the sentence with a 2 s highlight
- **B4 ✅** — Settings that stick: dark/light theme (full CSS-var flip), reading font size (14–24px actually reaches `.para`), font family picker (System/Georgia/Palatino/Verdana), speed + voice — saved to server `PUT/GET /api/settings` with localStorage fallback
- **B5 ✅** — Drag-drop upload (full-window drop overlay), file size limit (200 MB, server 413 + client pre-check), keyboard shortcuts (Space = play/pause, ←/→ = chapter, Esc = close search)
- **B6 ✅** — API cleanup: dead global `GET /api/search` removed, `DELETE` missing book → 404 (was 500), dead frontend settings handlers removed, error shapes verified `{"detail": ...}`
- **B7 ✅** — Tests + deploy: `run_tests.py` (one command, all 6 suites), `.dockerignore` (image no longer ships `.venv`), README deploy docs (HF Spaces + Docker), Dockerfile audited
- **B8 ✅** — SQLite storage (P1): one `books.db` for books/progress/settings/marks; legacy JSON migration on boot; originals kept on disk
- **B9 ✅** — HTML files (P2): `.html`/`.htm` upload, chapter split on headings, junk stripped
- **B10 ✅** — OCR for scanned PDFs (P2): detect no text layer → tesseract OCR if available, else graceful warning on status/book meta + UI toast
- **B11 ✅** — Bookmarks and highlights
- **B12 ✅** — Bottom playback bar on phones

- **B13 ✅** — Reader survives the map: "Mental Map" opens as a full-screen overlay so playback, AI cleanup and reading position keep running underneath; closing the overlay returns you exactly where you were (tests 19/19, 12-24; manual test pending)

---

## What's missing ❌

**Must have (P0)**

**Should have (P1)**
- ~~Move storage into one SQLite database~~ → B8 ✅

**Nice to have (P2)**
- ~~HTML files, OCR for scanned PDFs~~ → B9/B10 ✅
- ~~Bookmarks + highlights~~ → B11 ✅
- ~~Phone bottom-bar layout~~ → B12 ✅

---

## Time estimate

| Phase | Work | Time |
|-------|------|------|
| B0 | Move into Populate | 1–2 h |
| B1 ✅ | Page numbers + TOC | done |
| B1b ✅ | Readable structure: text quality, finer TOC split, expandable sidebar, page breaks | done |
| B1c ✅ | Reading polish: adaptive chapters, heading strip, paragraph-first sentences | done |
| B1d ✅ | Clean pages + trusted TOC: junk filter, page-text cross-check, page numbers/headers stripped | done |
| B1e ✅ | Layout model: vision-based header strip + heading candidates + async parse progress | done |
| B2 ✅ | Save progress + resume | done |
| B3 ✅ | Search | done |
| B4 ✅ | Font/theme/view upgrades | done |
| B5 ✅ | Drag-drop, shortcuts, settings | done |
| B6 ✅ | API cleanup | done |
| B7 ✅ | Tests + deploy | done |
| B8 ✅ | SQLite storage | done |
| B9 ✅ | HTML files | done |
| B10 ✅ | OCR scanned PDFs | done |
- B11 ✅ | Bookmarks + highlights | done |
| B12 ✅ | Phone bottom-bar | done |
| B13 ✅ | Reader keeps running under the map overlay | done |
| **Total** | | **22–32 h** |

**→ 3–5 working days** (2–3 focused days)

**First checkpoint:** after B2 you can upload a PDF, search it, and reopen it where you left off.
