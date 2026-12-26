# B1b — Readable structure ✅

**Feature:** Book Reader
**Completed:** 2026-12-21

## What was done
- **Text quality (diagnosed first):** extraction order already correct (sort=True changed 0/60 pages), no running headers in the target book — added defensive fixes anyway:
  - `_repair_text` in `_clean_text`: replacement chars, control chars, NBSP, classic mojibake (`â€™` → `’` etc.)
  - `_strip_repeated_lines`: removes header/footer lines repeated on ≥25% of pages (no-op on clean books)
- **Finest TOC split:** `_split_by_outline` walks ALL outline levels — level-1 entries with children become group headers, leaves become chapters, first child absorbs the parent's opener page, `level` + `section` recorded per chapter
- **Size cap:** chapters > 90k chars sub-split at page boundaries (`(1/2)` titles), page numbers preserved
- **Expandable sidebar:** tree — ▸ section groups (with page range badge) → indented chapter children, collapse/expand, active highlight
- **Inline page breaks:** `— p. 42 —` divider in the text wherever the sentence's page changes (from existing `sentence_pages`)
- **Resume hardened:** scroll tracking (wheel/touch + debounced save of topmost visible sentence), `keepalive` save on tab close (`beforeunload`), Stop no longer wipes the saved spot

## Code
- `book-reader\parsers.py` — `_repair_text`, `_strip_repeated_lines`, `_split_by_outline`, `_cap_chapters`
- `book-reader\app.py` — `level` + `section` in summary
- `book-reader\static\index.html` — tree sidebar, `.pgbreak` dividers, scroll/beacon/stop save logic

## Verified
- `test_br02_page_numbers.py` → **ALL B1 TESTS PASSED** (incl. new: outline levels, size cap, repair, header strip)
- `test_br03_save_resume.py` → **ALL B2 TESTS PASSED**
- Dry-run on *Gardens of the Moon* (594p): **14 mega-chapters → 36 chapters**, BOOK ONE split into CHAPTER ONE–FOUR, CHAPTER NINE auto-split (1/2)/(2/2), sections intact

**Plan sheet:** `..\..\docs\1-book-reader\BR04-readable-structure_plan.md`

**Note:** parser changes require a server restart; existing uploads need re-uploading to get the new structure.
