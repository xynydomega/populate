import tempfile
from pathlib import Path

import fitz
from fastapi.testclient import TestClient

import app as appmod
import parsers

tmp = Path(tempfile.mkdtemp())

# --- PDF with a real embedded TOC: entries at pages 1, 2, 4 of 4 ---
doc = fitz.open()
for i in range(4):
    p = doc.new_page()
    if i == 0:
        p.insert_text((72, 72), "Intro", fontsize=18)
    elif i == 1:
        p.insert_text((72, 72), "First Chapter", fontsize=18)
    elif i == 3:
        p.insert_text((72, 72), "Third Chapter", fontsize=18)
    p.insert_text((72, 110), (f"Body paragraph number {i}. " + "Lorem ipsum dolor sit amet. ") * 6)
doc.set_toc([[1, "Intro", 1], [1, "First Chapter", 2], [1, "Third Chapter", 4]])
toc_pdf = tmp / "toc.pdf"
doc.save(toc_pdf)
doc.close()

chapters, meta = parsers.parse_book(toc_pdf)
assert meta["pages"] == 4, meta
assert [c["title"] for c in chapters] == ["Intro", "First Chapter", "Third Chapter"], [c["title"] for c in chapters]
assert [c["page_start"] for c in chapters] == [1, 2, 4], chapters
assert chapters[1]["page_end"] == 3, chapters[1]
assert all(c.get("segments") for c in chapters)
print("TOC pdf OK:", [(c["title"], c["page_start"], c["page_end"]) for c in chapters])

# --- PDF without TOC: heading regex must map chapters to pages ---
doc = fitz.open()
for i in range(1, 4):
    p = doc.new_page()
    p.insert_text((72, 72), f"Chapter {i}: Section {i}", fontsize=16)
    p.insert_text((72, 110), ("Some sentence here about things. " * 10))
head_pdf = tmp / "headings.pdf"
doc.save(head_pdf)
doc.close()

chapters, meta = parsers.parse_book(head_pdf)
assert meta["pages"] == 3, meta
assert [c["page_start"] for c in chapters] == [1, 2, 3], chapters
assert all(c.get("segments") for c in chapters)
print("Heading pdf OK:", [(c["title"], c["page_start"], c["page_end"]) for c in chapters])

# --- TXT unchanged: no pages, no segments ---
sample = Path(__file__).parent / "books" / "sample.txt"
chapters, meta = parsers.parse_book(sample)
assert meta["pages"] is None
assert len(chapters) == 2
assert not any(c.get("segments") for c in chapters)
print("TXT OK:", [c["title"] for c in chapters])

# --- API level ---
from testutil import upload_book

with TestClient(appmod.app) as client:
    book = upload_book(client, "toc.pdf", toc_pdf.read_bytes(), "application/pdf")
    assert book["pages"] == 4, book
    assert book["chapters"][1]["page_start"] == 2 and book["chapters"][1]["page_end"] == 3

    r = client.get(f"/api/books/{book['id']}/chapters/1")
    r.raise_for_status()
    ch = r.json()
    assert ch["page_start"] == 2 and ch["page_end"] == 3, ch
    sp = ch["sentence_pages"]
    assert sp and len(sp) == len(ch["sentences"]), (len(sp or []), len(ch["sentences"]))
    assert set(sp) == {2, 3}, sorted(set(sp))
    print("API chapter 1 pages:", sorted(set(sp)), "| sentences:", len(ch["sentences"]))
    client.delete(f"/api/books/{book['id']}")

    # regression: plain txt upload still behaves like the old e2e test
    book = upload_book(client, sample.name, sample.read_bytes(), "text/plain")
    assert len(book["chapters"]) == 2, book
    assert book["pages"] is None
    r = client.get(f"/api/books/{book['id']}/chapters/0")
    ch = r.json()
    assert ch["sentences"][0].startswith("It was a bright"), ch["sentences"][0]
    assert ch["sentence_pages"] is None
    r = client.post("/api/tts", json={"text": ch["sentences"][0], "voice": "en_US-lessac-medium", "speed": 1.0})
    r.raise_for_status()
    assert r.content[:4] == b"RIFF" and len(r.content) > 10000
    print("TXT API + TTS OK, wav bytes:", len(r.content))
    client.delete(f"/api/books/{book['id']}")

# --- B1c: small outline group stays whole (adaptive descent) ---
doc = fitz.open()
for i in range(4):
    p = doc.new_page()
    p.insert_text((72, 72), f"Page {i + 1} body.", fontsize=12)
    p.insert_text((72, 100), "Content words here. " * 10)
doc.set_toc([[1, "BOOK A", 1], [2, "CH1", 2], [2, "CH2", 3], [1, "BOOK B", 4]])
outline_pdf = tmp / "outline.pdf"
doc.save(outline_pdf)
doc.close()

chapters, meta = parsers.parse_book(outline_pdf)
titles = [c["title"] for c in chapters]
assert titles == ["BOOK A", "BOOK B"], titles
assert [c["page_start"] for c in chapters] == [1, 4], chapters
assert chapters[0]["page_end"] == 3 and chapters[1]["page_end"] == 4, chapters
assert all(c["level"] == 1 and c["section"] is None for c in chapters), chapters
print("Outline small-group OK:", [(c["title"], c["page_start"], c["page_end"]) for c in chapters])

# --- B1c: adaptive descent — big parent splits into children, first absorbs opener ---
pages = [(i, "x" * 12_000) for i in range(1, 9)]
entries = [(1, "BOOK X", 1), (2, "CH A", 3), (2, "CH B", 6)]
chs = parsers._split_by_outline(entries, pages, 8)
assert [c["title"] for c in chs] == ["CH A", "CH B"], [c["title"] for c in chs]
assert chs[0]["page_start"] == 1 and chs[0]["page_end"] == 5, chs[0]
assert chs[1]["page_start"] == 6 and chs[1]["page_end"] == 8, chs[1]
assert chs[0]["section"] == "BOOK X" and chs[0]["level"] == 2, chs[0]
assert all(len(c["text"]) <= parsers.MAX_CHAPTER_CHARS for c in chs)
print("Adaptive descent OK")

# --- B1c: big parent with only tiny children stays whole (cap splits later) ---
entries = [(1, "BIG", 1)] + [(2, f"s{i}", 1 + i) for i in range(1, 12)]
pages = [(i, "z" * 8_000) for i in range(1, 13)]
chs = parsers._split_by_outline(entries, pages, 12)
assert len(chs) == 1 and chs[0]["title"] == "BIG", [(c["title"], len(c["text"])) for c in chs]
print("Fine-grained children guard OK")

# --- B1c: same-page sibling dropped (no exclusive content) ---
entries = [(1, "Root", 1), (2, "MODULE 1", 5), (2, "Unit One", 5), (2, "Unit Two", 8)]
pages = [(i, "q" * 12_000) for i in range(1, 11)]
chs = parsers._split_by_outline(entries, pages, 10)
assert [c["title"] for c in chs] == ["Unit One", "Unit Two"], [c["title"] for c in chs]
assert chs[0]["page_start"] == 1 and chs[1]["page_end"] == 10, chs
print("Same-page sibling OK")

# --- B1c: dot-leader TOC titles are not boundaries ---
entries = [(1, "Front", 1), (2, "Course Competencies............iv", 2), (2, "Real Chapter", 5)]
pages = [(i, "w" * 12_000) for i in range(1, 11)]
chs = parsers._split_by_outline(entries, pages, 10)
assert all("...." not in c["title"] for c in chs), [c["title"] for c in chs]
assert [c["title"] for c in chs] == ["Real Chapter"], [c["title"] for c in chs]
assert chs[0]["page_start"] == 1, chs[0]
print("Dot-leader sanitize OK")

# --- B1c: heading lines stripped from body (incl. section via dash normalization) ---
body = "BOOK ONE \u2014 PALE\n... In the eighth year something happened.\nCHAPTER ONE\nThe old stones ran."
cleaned = parsers._strip_heading_lines(body, ["CHAPTER ONE", "BOOK ONE - PALE"])
assert "BOOK ONE" not in cleaned and "CHAPTER ONE" not in cleaned, repr(cleaned)
assert "eighth year" in cleaned and "old stones" in cleaned, repr(cleaned)
print("Heading strip OK:", repr(cleaned.splitlines()[0]))

# --- B1d: junk bookmarks (questions/labels) never become chapters ---
entries = [
    (1, "Course Guide", 1),
    (2, "UNIT 1 LISTENING", 3),
    (2, "1.  Which institution is Nigeria's only single-mode Open and Distance Learning university?", 6),
    (2, "Unit Structure", 8),
    (2, "UNIT 2: SPEAKING", 8),
    (2, "Reflective Thinking", 12),
]
pages = [(i, "x" * 8_000) for i in range(1, 15)]
chs = parsers._split_by_outline(entries, pages, 14)
assert [c["title"] for c in chs] == ["UNIT 1 LISTENING", "UNIT 2: SPEAKING"], [
    c["title"] for c in chs
]
assert chs[0]["page_start"] == 1, chs[0]
assert chs[1]["page_end"] == 14, chs[1]
print("Junk bookmark filter OK")

# --- B1d: cross-check — boundary only valid if its heading appears on the page ---
entries = [(1, "Big Book", 1), (2, "REAL HEADING HERE", 3), (2, "FAKE ENTRY TITLE", 8)]
pages = [
    (i, ("REAL HEADING HERE\n" if i == 3 else "") + "body words " * 800)
    for i in range(1, 15)
]
chs = parsers._split_by_outline(entries, pages, 14)
assert [c["title"] for c in chs] == ["REAL HEADING HERE"], [c["title"] for c in chs]
print("Page-text cross-check OK")

# --- B1b: size cap splits mega chapters at page boundaries ---
mega = {
    "title": "MEGA",
    "text": "x" * 200_000,
    "segments": [{"page": p, "text": "y" * 30_000} for p in range(1, 8)],
    "page_start": 1,
    "page_end": 7,
    "level": 1,
}
capped = parsers._cap_chapters([mega])
assert len(capped) > 1, len(capped)
assert capped[0]["page_start"] == 1 and capped[-1]["page_end"] == 7
assert all("level" in c for c in capped)
print("Size cap OK:", len(capped), "parts")

# --- B1b: text repair ---
fixed = parsers._repair_text("A \ufffd B \u00a0C \x01D")
assert "\ufffd" not in fixed and "\x01" not in fixed and "\u00a0" not in fixed
assert "A" in fixed and "C" in fixed and "D" in fixed
moji = parsers._repair_text("said \u00e2\u20ac\u2122ok")
assert moji == "said \u2019ok", repr(moji)
bullets = parsers._repair_text("Item one\n\ufffd\nNext \ufffd line\nLast line")
assert bullets.splitlines()[1] == "\u2022", repr(bullets)
assert "Next \u2022 line" in bullets, repr(bullets)
print("Repair OK")

# --- B1c: line-end hyphenation joined ---
assert parsers._clean_text("face-\nto-face and well-\nknown") == "face-to-face and well-known"
print("Hyphen join OK")

# --- B1c: repeated running headers stripped (short lines too, incl. trailing-number variants) ---
pgs = [
    (i, f"NOU107\nSTUDY GUIDE FOR THE DISTANCE LEARNER\n{i}\nreal content page {i} line one")
    for i in range(1, 41)
]
stripped = parsers._strip_repeated_lines(pgs)
assert all("NOU107" not in t and "STUDY GUIDE" not in t for _, t in stripped)
assert all(f"real content page {i}" in t for i, t in stripped)

trailing = [(i, f"MY HEADER {i}\nbody text unique {i} here") for i in range(1, 41)]
stripped_t = parsers._strip_repeated_lines(trailing)
assert all("MY HEADER" not in t for _, t in stripped_t), stripped_t[0]
assert all(f"body text unique {i} here" in t for i, (_, t) in enumerate(stripped_t, 1))
print("Header strip OK")

# --- B1d: standalone page numbers removed at page edges, kept mid-page ---
edge = [
    (1, "42\ncontent alpha\n55\ncontent omega\n43"),
    (2, "- 7 -\ncontent beta\n88\ncontent gamma\n- 8 -"),
    (3, "iv\ncontent delta\nviii"),
    (4, "Page 12\ncontent epsilon\nPage 13 of 99"),
]
edge_out = parsers._strip_page_numbers(edge)
assert edge_out[0][1] == "content alpha\n55\ncontent omega", repr(edge_out[0][1])
assert edge_out[1][1] == "content beta\n88\ncontent gamma", repr(edge_out[1][1])
assert edge_out[2][1] == "content delta", repr(edge_out[2][1])
assert edge_out[3][1] == "content epsilon", repr(edge_out[3][1])
# one-word paragraphs like "i" are never touched
assert parsers._strip_page_numbers([(1, "i\ncontent")])[0][1] == "i\ncontent"
# full pipeline: header lines + page number gone, content intact
pipe = parsers._strip_page_numbers(
    parsers._strip_repeated_lines(
        [(i, f"NOU107\nSTUDY GUIDE\n{i}\nreal content for page {i} here") for i in range(1, 41)]
    )
)
assert all(t == f"real content for page {i} here" for i, (_, t) in enumerate(pipe, 1)), pipe[:3]
print("Page numbers OK")

# --- B1c: paragraph-first sentence split (never glue across paragraphs) ---
import tts

sents = tts.split_sentences(
    "First paragraph ends here. Second sentence stays here.\n\nNo period in this paragraph\n\nAnd another one"
)
assert sents == [
    "First paragraph ends here.",
    "Second sentence stays here.",
    "No period in this paragraph",
    "And another one",
], sents
soft = tts.split_sentences("line one wraps\nonto next line here. Done.")
assert soft == ["line one wraps onto next line here.", "Done."], soft
print("Paragraph split OK:", sents)

# --- B1e: layout region helpers ---
import layout as layoutmod

# bbox centre inside exactly one region -> that class; outside -> None
regions = [
    {"cls": "Page-header", "score": 0.9, "x1": 0, "y1": 0, "x2": 1200, "y2": 90},
    {"cls": "Text", "score": 0.8, "x1": 100, "y1": 100, "x2": 1100, "y2": 1500},
    {"cls": "Section-header", "score": 0.7, "x1": 120, "y1": 300, "x2": 600, "y2": 340},
]
assert layoutmod.region_for_bbox((10, 20, 200, 60), regions) == "Page-header"
assert layoutmod.region_for_bbox((130, 310, 400, 335), regions) == "Section-header"  # smallest wins
assert layoutmod.region_for_bbox((5, 1600, 50, 1650), regions) is None  # below all
assert layoutmod.region_for_bbox((0, 0, 10, 10), []) is None
print("region_for_bbox OK")

# synthetic outline entries: dupes/edge-lines/junk dropped; needs >=2; gap filter
cands = [
    (1, "42", "Section-header"),                      # page-number line
    (1, "Unit Structure", "Section-header"),          # junk label
    (1, "CHAPTER ONE: THE START", "Section-header"),
    (5, "CHAPTER ONE: THE START", "Section-header"),  # duplicate text
    (6, "Which of these is true?", "Section-header"), # question junk
    (7, "CHAPTER TWO: THE MIDDLE", "Section-header"),
    (7, "tiny", "Section-header"),                    # <3 chars
]
pgs = [(i, "x" * 500) for i in range(1, 15)]
synth = parsers._synthetic_entries(cands, pgs, 14)
assert [t for _l, t, _p in synth] == ["CHAPTER ONE: THE START", "CHAPTER TWO: THE MIDDLE"], synth
assert len(parsers._synthetic_entries(cands[:1], pgs, 14)) == 0  # single entry not enough

# gap filter: same-level entry too close to previous is dropped
close = [
    (1, "ALPHA SECTION HEADING", "Section-header"),
    (1, "BETA SECTION HEADING", "Section-header"),    # same page, same level
    (10, "GAMMA SECTION HEADING", "Section-header"),
]
pgs2 = [(i, "y" * 500) for i in range(1, 15)]
synth2 = parsers._synthetic_entries(close, pgs2, 14)
assert [t for _l, t, _p in synth2] == ["ALPHA SECTION HEADING", "GAMMA SECTION HEADING"], synth2

# Title class maps to level 1, Section-header to level 2
lvl = parsers._synthetic_entries(
    [(1, "THE GREAT NOVEL TITLE", "Title"), (4, "A SECTION WITH NAME", "Section-header")],
    pgs2, 14,
)
assert lvl and lvl[0][0] == 1 and lvl[1][0] == 2, lvl
print("synthetic entries OK")

# candidate heading cross-check: visual heading rescues a TOC entry the text check missed
assert parsers._candidate_has_heading(["UNIT 2: SPEAKING"], "UNIT 2: SPEAKING")
assert parsers._candidate_has_heading(["UNIT 2: SPEAKING AND LISTENING"], "UNIT 2: SPEAKING")
assert not parsers._candidate_has_heading(["SOMETHING ELSE ENTIRELY"], "UNIT 2: SPEAKING")
assert parsers._candidate_has_heading([], "short")  # <8 chars always passes
print("candidate cross-check OK")

# BOOK_READER_LAYOUT=0 disables the detector (graceful pre-B1e path)
import os

os.environ["BOOK_READER_LAYOUT"] = "0"
layoutmod.reset()
assert layoutmod.available() is False
assert layoutmod.detect(None) == []
os.environ.pop("BOOK_READER_LAYOUT", None)
layoutmod.reset()
print("layout off-switch OK")

# _page_with_layout drops junk-region lines and collects heading lines (mocked detect)
if layoutmod.available():
    doc = fitz.open()
    p = doc.new_page()
    p.insert_text((72, 36), "RUNNING HEADER LINE", fontsize=10)
    p.insert_text((72, 400), "Section Alpha", fontsize=16)
    p.insert_text((72, 430), "Real body words live here.", fontsize=12)
    orig_detect = layoutmod.detect
    layoutmod.detect = lambda rgb, conf=0.35: [
        {"cls": "Page-header", "score": 0.95, "x1": 0, "y1": 0,
         "x2": rgb.shape[1], "y2": 100},
        {"cls": "Section-header", "score": 0.9, "x1": 100, "y1": 780,
         "x2": 900, "y2": 840},
    ]
    try:
        text, heads = parsers._page_with_layout(p, layoutmod)
    finally:
        layoutmod.detect = orig_detect
        doc.close()
    assert "RUNNING HEADER LINE" not in text, repr(text)
    assert "Real body words live here." in text, repr(text)
    assert "Section Alpha" in text, repr(text)
    assert heads == [("Section Alpha", "Section-header")], heads
    print("page_with_layout mocked regions OK")
else:
    print("page_with_layout mocked regions SKIPPED (model unavailable)")

print("ALL B1 TESTS PASSED")
