# BR20 Reading Format — Completed Record

## Status
- **2026-12-26 13:51:** phase 2 built. 🧪 Manual check pending (re-upload PHY101, compare pages 51–71).
- Phases 1–2 done. Phases 3–6 (symbols, pictures, explain, other formats) not started.

## What was built
- **Phase 1 (2026-12-25, uncommitted in working tree):** `blocks.py` rebuilds a PDF's structure as ordered blocks (heading with level, paragraph, list) using font size/boldness/position; joins broken lines; drops contents lines, running headers and page numbers. `parsers.py` applies it to PDFs (try/except, plain text kept on failure). Chapters keep their words or the old text stays (≥85% word check).
- **Phase 2 (2026-12-26 13:51):** `app.py` chapter API returns `blocks`. `static\index.html` renders blocks as styled containers: heading sentences bigger/bolder, list sentences indented; every sentence stays a tappable `<p id="sent-i">`, so sentence tap, highlight mode, search jump, bookmarks and read-aloud work unchanged. Chapters without blocks render exactly as before (one fallback paragraph block).

## Tests and results
- `test_br20_reading_format.py`: **passed** (2026-12-26). Phase 1 part: heading/paragraph/list kinds, page number dropped, sentence counts align with blocks, lossy chapter untouched. Phase 2 part: uploaded the synthetic PDF via the API, chapter response contains `blocks` with kinds `[heading, paragraph, list, list]`, starts/cumulative counts align with `sentences`.
- Full suite (`run_tests.py` via `.venv312`): **ALL 31 SUITES PASSED** (2026-12-26 13:51).
- Note: system Python 3.14 cannot run `test_au01_kokoro_voices.py` (needs `.venv312`); unrelated to BR20.

## Files changed (phase 2)
- `book-reader\app.py` — `get_chapter` returns `"blocks"`.
- `book-reader\static\index.html` — `renderStage()` groups sentences into `.blk` containers by block kind; `.blk-heading .para` / `.blk-list .para` styles.
- `book-reader\test_br20_reading_format.py` — API-level blocks assertion.
- Docs: this record, `BR20-reading-format_plan.md`, `CBC PEDIGREE.md`, `CHANGELOG.md`.

## What the user can do
- Re-upload a PDF (e.g. PHY101, as a **second copy** — bookmarks/highlights on the old copy do not carry over) and read it with headings/lists shown properly on a phone; listen as before.
- Manual check: compare pages 51–71 with the original (expected: headings separate from text; no contents lines as headings; no words lost).

## Known limits
- PDFs only (phases 3–6: superscripts/subscripts, formula/table/figure cut-outs, vision explanations, DOCX/EPUB/HTML blocks — not built).
- Scanned pages (OCR) will be less tidy.
- Headings are block sentences styled as headings; they are still read aloud as sentences.

## Fix (2026-12-26 14:15) — manual check found real-world gaps
User re-uploaded PHY101 and reported: bullets ran together; contents ran together like a sentence. Verified on `books\172f0689cc55\original.pdf`:
- Cause 1: bullet/number markers (`●`, `17.`) extract as their own line at the same y as the item text, so `_BULLET` never matched. Fix: `_fold()` in `blocks.py` glues a lone-marker line to the next same-page/same-y line. Verified: p.5 → 5 separate list blocks; p.7 objectives/materials → separate list blocks.
- Cause 2: contents entries are a title line + a separate bare page-number line; dropping titles tripped the 85% word guard and rejected the chapter. Fix: contents entries are kept as list blocks (`Title — p. iv`), leaders stripped (dots, `•`, `…` runs). Verified: p.3 entries neat, one per line.
- Headers: repeat threshold `page_count // 10` → `// 25`. Verified: `PHY 101` gone everywhere; 1 `COURSE GUIDE` survivor remains.
- No vertical words in sentences: folding touches only pure-marker lines; normal wrapped lines still join into paragraphs (3,100 blocks on PHY101; single-word blocks are unit titles).
- MiniLM considered and not used: it judges meaning (AI17 grouping), not page geometry; layout detection stays rule-based.
- Tests: new cases in `test_br20_reading_format.py` (separate-span bullet/number, two-line contents, repeated header, `•`-leader regex) passed; full suite **31/31** (`.venv312`, 2026-12-26 14:15).
- 🧪 Manual re-check pending: re-upload PHY101, view pages 3, 5, 7. Books are parsed once at upload — old copies never change (delete old PHY101 copies).
