# Reading polish — B1c

**Feature:** Book Reader · **Part of:** C.B.C → `Book reader`
**Status:** ✅ done — tests passed (`test_br02_page_numbers.py` + `test_br03_save_resume.py`), dry-run on Gardens of the Moon: 32 chapters, zero glued headings, contiguous page coverage 3–594
**Estimate:** 3–4 h
**Type:** B1b follow-up (user report: "only Gardens of the Moon does what I want — break every book down to paragraphs")

---

## What it is

Two real-book problems after B1b:

1. **Glued headings** — the chapter opener line (`BOOK ONE — PALE`, `CHAPTER ONE`) stays in the body text, glued to the first sentence
2. **Book 2 (NOU107 course guide) unreadable** — 2 mega-chapters (505k chars), running headers glued mid-sentence (`…the Commonwealth NOU107 STUDY GUIDE…3 of Learning…`), bullets as tofu, hyphens split across lines; and a naive re-split gives **341 one-page chapters** (4-level outline with dot-leader TOC junk: `Course Competencies……iv`, `Question 2`…`Question 6`)
3. **Paragraphs destroyed** — the sentence splitter collapsed ALL whitespace first (`\s+ → " "`), gluing separate paragraphs into one blob

## What it does

1. **Adaptive outline split** — outline becomes a tree; a node is split into its children only when it is > 90k chars AND its biggest child is ≥ 10k (else it stays whole and the size-cap splits it). Same-page siblings with no exclusive content are dropped; dot-leader titles are never boundaries. Groups ≤ 90k stay whole (GLOSSARY = 1 chapter, not 5 letter-chunks)
2. **Heading-line strip** — body lines matching the chapter title or any ancestor (dash/whitespace-normalized) are removed from segments before joining
3. **Header cleanup hardening** — repeated-line strip now catches 4-char headers (`NOU107`) but never page numbers (digit-only lines are kept)
4. **Paragraph-first sentences** (`tts.split_sentences`) — split at blank lines FIRST, sentence-split inside each paragraph, never glue across paragraphs; soft single newlines (PDF line wraps) join within the paragraph
5. **Glyph fixes** — whole-line tofu bullets → `•`, inline space-adjacent tofu → `•`, line-end hyphenation joined (`face-\nto-face` → `face-to-face`)

---

## Steps

| # | Step | Where |
|---|------|-------|
| 1 | Tree-based adaptive descent + same-page skip + dot-leader sanitize in `_split_by_outline` | `parsers.py` |
| 2 | `_strip_heading_lines` / `_norm_title`; strip chapter + ancestor title lines from every segment | `parsers.py` |
| 3 | `_strip_repeated_lines`: min length 8→4, skip digit-only and dot-only lines | `parsers.py` |
| 4 | `_clean_text`: join `word-\nword`; `_repair_text`: bullet lines/inline → `•`, strip leftover PUA glyphs | `parsers.py` |
| 5 | `split_sentences`: paragraph-first (split `\n\n`, then sentences inside each) | `tts.py` |
| 6 | Tests: small-group fixture, adaptive descent, fine-child guard, same-page sibling, dot-leader, heading strip, hyphen, bullets, short-header strip, paragraph split | `test_br02_page_numbers.py` |
| 7 | Dry-run real book + this sheet + C.C | tests + C.C |

---

## Outcome when successful

1. Every book organizes like Gardens of the Moon: outline tree → reading-sized chapters, no glued headings
2. Course-guide style books land at ~Unit-level chapters (not 2 walls, not 341 crumbs)
3. Each rendered unit respects real paragraph boundaries — paragraphs never merge
4. No running headers mid-sentence, bullets readable, hyphens intact
5. All B1/B1b/B2 tests still pass

---

## Notes

- `parsers.py` + `tts.py` change → **server restart required**; existing uploads must be re-uploaded
- No frontend changes (B1b tree/dividers already render `level`/`section`)
- Progress made by: user report ("break it down until you get to paragraphs"); NOU107 PDF was deleted from `books/` before implementation — its patterns are covered by synthetic unit tests; re-upload it to verify live
