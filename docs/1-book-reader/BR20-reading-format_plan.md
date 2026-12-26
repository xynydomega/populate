# BR20 Reading Format - Build Plan (detour)

## Status
- **2026-12-25:** planned. **Approved 2026-12-25: phases 1-2.**
- **2026-12-26 13:45:** phase 2 approved by user. **Approved 2026-12-26: phase 2.**
- **2026-12-26 13:51:** phase 2 built. `app.py` chapter API returns `blocks`; `static\index.html` renders blocks as styled containers (headings bigger/bolder, lists indented), sentences still individually tappable. Tests: `test_br20_reading_format.py` passed; full suite 31/31 via `.venv312`. 🧪 Manual check pending: re-upload PHY101, compare pages 51-71.
- **2026-12-26 14:30:** proposal written for phases 3-4 (formulas, tables, figures). **Not approved. Detour paused for the day (user). Code unchanged.**

## Goal
Reflowed, phone-friendly text that can be read aloud, with headings, lists and formulas shown properly.

## Cause
PDF pages are flattened to plain text, then cut into sentences and shown one per line. Structure is lost on the way.

## Design
Each chapter is stored as ordered **blocks**: `heading` (with level), `paragraph`, `list`, `formula`, `table`, `figure`, each with its page.
Sentences are made from blocks, so read-aloud, search and AI17 keep working.

## Build Plan (one phase at a time)

| Phase | Steps | Files |
|---|---|---|
| 1 Blocks | Use font size, boldness and position to find headings, paragraphs and lists; join broken lines; drop contents lines and running headers | `blocks.py` (new), `parsers.py` |
| 2 Screen | Show blocks: real headings, paragraphs, lists; keep sentence tap, highlight and read-aloud. Chapter API returns `blocks`; the stage renders each block as a styled container (heading = heading style, list = list style), while every sentence stays a tappable `<p id="sent-i">` exactly as now | `app.py`, `static\index.html` |
| 3 Symbols | Keep superscripts and subscripts (10⁵, m₁): detect raised/lowered spans while reading lines and emit Unicode; repair common symbols (√ Δ θ ≈ × ÷ π ⁻ ² ³); a line that is mostly symbols becomes its own `formula` block instead of flowing into the paragraph | `blocks.py` |
| 4 Pictures | Cut out complex formulas, tables and figures as images: find symbol-heavy lines, ruled tables and image blocks; clip each region to a PNG stored with the book; the block carries the image and page; the stage shows the picture inline; read-aloud says "see formula" / "see table" / "see figure" for that block; the server serves cut-outs from the book folder | `blocks.py`, `app.py`, `static\index.html` |
| 5 Explain (optional) | Vision model reads a cut-out once; saved as unverified | to be planned |
| 6 Other formats | Same blocks for DOCX, EPUB, HTML | `parsers.py` |

Tests: `test_br20_reading_format.py`, added to `run_tests.py`. Phase 2 also asserts the chapter API returns `blocks` with sentence indices aligned. If another file needs changing, stop and ask.

## Test (PHY101 Unit 3)

| Phase | Expected |
|---|---|
| 1 | Headings separate from text; no contents lines as headings; no words lost |
| 2 | Looks right on a phone; read-aloud and search still work |
| 3 | Powers and subscripts match the book |
| 4 | Each cut-out formula is complete and in the right place |

## Manual Testing
Compare pages 51-71 with the original on a phone.

## Notes
- The original PDF is not kept, so PHY101 must be uploaded again. Old bookmarks and highlights on that copy would not carry over: upload it as a second copy and keep the old one.
- Scanned pages rely on OCR and will be less tidy.

## User Capabilities
Read a clean, well-arranged textbook on a phone, or listen to it.

**2026-12-25:** phase 1 built, 31/31 suites passed. Phase 2 needs one added file: `app.py` (chapter response must include `blocks`). Waiting for approval.

**2026-12-26 13:45:** phase 2 approved by user. Plan updated: phase 2 files are now `app.py` (chapter API returns `blocks`) and `static\index.html` (stage renders blocks as styled containers; sentences stay individually tappable). Building now.

**2026-12-26 13:51:** phase 2 built (see Status). Record: `BR20-reading-format_done.md`. Phases 3-6 (symbols, pictures, explain, other formats) not started.

**2026-12-26 14:30: proposal — formulas, tables and graphical arrangements (phases 3-4).** User manual check: "a bit better but formulas tables etc are still bad". Observed problems (PHY101): formulas garbled (e.g. `10 5` for 10⁵); tables flattened into running sentences; figures/diagrams missing from the text flow. Proposal:
- Phase 3 (symbols): raised/lowered spans → Unicode superscripts/subscripts; common-symbol repair; symbol-heavy lines become `formula` blocks.
- Phase 4 (pictures): clip formula/table/figure regions to PNGs stored with the book; show inline in the stage; read-aloud announces "see formula/table/figure"; server serves the cut-outs.
Expected: powers/subscripts match the book (phase 3); every cut-out complete and in place, pages 51-71 readable (phase 4). Tests: extend `test_br20_reading_format.py` (raised-span synthetic PDF; table/figure region synthetic PDF). **Not approved. Detour paused for the day. Next step when resumed: user go-ahead, then build phase 3, then phase 4.**

**2026-12-26 14:08: fix approved by user** (manual check on PHY101 found real-world gaps). Diagnosis (verified on `books\172f0689cc55\original.pdf`): bullet/number markers are extracted as their own line at the same y as the item text, so `_BULLET` never matched; contents title and page number are separate lines, and dropping titles tripped the 85% word guard, rejecting the whole chapter. MiniLM considered: it judges meaning (AI17 grouping), not page geometry — not used for layout. Fix steps:
1. `blocks.py` `_lines()`: also yield `x0`.
2. `blocks.py` `pdf_blocks()`: fold a lone-marker line (`●`, `17.`, `(i)`) into the next same-page line; fold a contents title line with a following bare page-number line, strip leaders, keep as `list` blocks (`Title — p. iv`). Only marker lines fold — normal sentences never split into vertical words.
3. `blocks.py`: header repeat threshold `page_count // 10` → `page_count // 25` (drops front-matter headers like `COURSE GUIDE`).
4. Tests in `test_br20_reading_format.py`: separate-span bullet/number; two-line contents; repeated header pages.
Files: `blocks.py`, `test_br20_reading_format.py`, docs. **Approved 2026-12-26: fix.**

**2026-12-26 14:15:** fix built. Verified on the real PHY101 PDF: p.5 bullets are 5 separate list blocks; p.3 contents entries are neat `Title — p. N` list blocks; p.7 numbered items separate; `PHY 101` headers gone, 1 `COURSE GUIDE` survivor. No vertical words in sentences (3,100 blocks; single-word blocks are unit titles). Tests: `test_br20_reading_format.py` passed; full suite **31/31** (`.venv312`). 🧪 Manual re-check pending: re-upload PHY101 (old copies never re-parse) and look at pages 3, 5, 7.
