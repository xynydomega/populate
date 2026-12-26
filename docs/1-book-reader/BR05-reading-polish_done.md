# B1c — Reading polish ✅

**Feature:** Book Reader
**Completed:** 2026-12-21

## What was done
- **Adaptive outline split** (`parsers.py::_split_by_outline` rewrite): outline → tree; descend only when node > 90k chars AND biggest child ≥ 10k (else whole + size-cap fallback). Same-page siblings with no exclusive content dropped; dot-leader TOC titles (`Course Competencies……iv`) never become boundaries. Small groups stay whole (GLOSSARY = 1 chapter, not 5 letter-chunks)
- **Heading-line strip**: `_strip_heading_lines` + `_norm_title` (dash/whitespace/case normalized) remove chapter and ancestor title lines from every segment — no more `BOOK ONE — PALE` / `CHAPTER ONE` glued to the first sentence
- **Header strip hardened**: min line length 8→4 (catches `NOU107`), digit-only lines (page numbers) and dot-only lines kept
- **Paragraph-first sentences** (`tts.py::split_sentences`): split at blank lines FIRST, sentence-split within each paragraph — paragraphs never glue together; soft PDF line-wraps join inside the paragraph
- **Glyph fixes**: whole-line tofu → `•`, inline space-adjacent tofu → `•`, leftover private-use glyphs removed, line-end hyphenation joined (`face-\nto-face` → `face-to-face`)

## Code
- `book-reader\parsers.py` — `_split_by_outline` (tree/adaptive), `_norm_title`, `_strip_heading_lines`, `_strip_repeated_lines`, `_repair_text`, `_clean_text`
- `book-reader\tts.py` — `split_sentences`
- `book-reader\test_br02_page_numbers.py` — fixture rewrite + 8 new test blocks

## Verified
- `test_br02_page_numbers.py` → **ALL B1 TESTS PASSED** (adaptive descent, fine-child guard, same-page sibling, dot-leader, heading strip, hyphen, bullets, short-header strip, paragraph split)
- `test_br03_save_resume.py` → **ALL B2 TESTS PASSED**
- Dry-run *Gardens of the Moon* (594p): **32 chapters**, contiguous pages 3–594 (zero gaps), CHAPTER ONE starts with clean epigraph (no glued headings), 41 paragraphs / 761 sentences, max chapter 91,818 chars

**Plan sheet:** `..\..\docs\1-book-reader\BR05-reading-polish_plan.md`

**Note:** `parsers.py`/`tts.py` changes require a server restart; re-upload books to get the new structure. NOU107 PDF was deleted before implementation — its outline patterns (flat siblings, dot leaders, deep levels) are covered by synthetic tests; re-upload to verify live.
