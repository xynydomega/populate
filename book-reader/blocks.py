"""BR20 phase 1: rebuild a PDF's structure as ordered blocks (heading, paragraph, list).

Uses font size, boldness and position. apply() adds chapter["blocks"] and matching
"segments"/"text", so sentence numbers line up with the blocks.
_fold() first rejoins pieces extraction split apart: a lone list marker ('●', '17.')
with the item text after it on the same line, and a contents title with its page number.
"""

import re
from collections import Counter

import tts

_BULLET = re.compile(r"^([•·▪‣●◦\uf0b7\uf0d8*-]\s+|\(?([ivx]{1,4}|[a-zA-Z]|\d{1,2})\)\s+|([a-z]|\d{1,2})\.\s+)")
_NUMBERED = re.compile(r"^([1-9]\d?(\.\d{1,2})+\.?(\s+[A-Z][A-Za-z]{2}|$)|(UNIT|MODULE|Unit|Module)\s+\d+\b)")
_BARE = re.compile(r"^[1-9]\d?(\.\d)+$")
_CONTENTS = re.compile(r"(\.\s?){6,}|[.·•…]{4,}[.·•…\d\s]*$")
_PAGE_NO = re.compile(r"^(\d{1,4}|[ivxl]{1,6})$", re.I)
_MARKER_ONLY = re.compile(r"^([•·▪◦‣●\uf0b7\uf0d8*-]|\d{1,3}\.|\(?(?:[ivx]{1,4}|[a-zA-Z]|\d{1,2})\)|[a-z]\.)$")
_LEADER = re.compile(r"[.·•…]{2,}")


def _norm(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "", text.lower())


def _lines(doc):
    for number, page in enumerate(doc, 1):
        height = page.rect.height
        for block_no, block in enumerate(page.get_text("dict")["blocks"]):
            for line in block.get("lines", []):
                spans = [s for s in line["spans"] if s["text"].strip()]
                text = " ".join("".join(s["text"] for s in line["spans"]).split())
                if not spans or not text:
                    continue
                y0, y1 = line["bbox"][1], line["bbox"][3]
                yield {"page": number, "block": block_no, "text": text, "x0": line["bbox"][0],
                       "y0": y0, "y1": y1,
                       "size": max(s["size"] for s in spans),
                       "bold": all(s["flags"] & 16 or "bold" in s["font"].lower() for s in spans),
                       "edge": y0 < height * 0.08 or y1 > height * 0.92}


def _fold(lines):
    """Glue pieces extraction split apart. A lone list marker ('●', '17.', '(i)') joins
    the item text after it on the same line. A contents title joins its bare page number.
    Contents entries are flagged ("contents") and kept as list items."""
    out = []
    i = 0
    while i < len(lines):
        ln = lines[i]
        if _CONTENTS.search(ln["text"]):
            title = _LEADER.sub("", ln["text"]).strip()
            page = None
            parts = title.rsplit(None, 1)
            if len(parts) == 2 and _PAGE_NO.match(parts[1]):
                title, page = parts[0], parts[1]
            nxt = lines[i + 1] if i + 1 < len(lines) else None
            if page is None and nxt and nxt["page"] == ln["page"] and _PAGE_NO.match(nxt["text"]) \
                    and abs(nxt["y0"] - ln["y0"]) <= 2:
                page, i = nxt["text"], i + 1
            text = f"{title} — p. {page}" if page else title
            out.append({**ln, "text": text, "contents": True})
        elif out and _MARKER_ONLY.match(out[-1]["text"]) and ln["page"] == out[-1]["page"] \
                and abs(ln["y0"] - out[-1]["y0"]) <= 2:
            prev = out.pop()
            out.append({**ln, "text": prev["text"] + " " + ln["text"]})
        else:
            out.append(ln)
        i += 1
    return out


def pdf_blocks(doc) -> list[dict]:
    lines = _fold(list(_lines(doc)))
    if not lines:
        return []
    sizes = Counter()
    for line in lines:
        sizes[round(line["size"])] += len(line["text"])
    body = sizes.most_common(1)[0][0]
    edges = Counter(re.sub(r"\d+", "#", ln["text"]) for ln in lines if ln["edge"])
    repeat = max(3, doc.page_count // 25)  # front-matter headers repeat only a few times

    def near_bold(a, b):  # two bold body-size lines together are a sentence, not headings
        return (a and b and a["bold"] and b["bold"] and a["page"] == b["page"]
                and max(a["size"], b["size"]) < body * 1.15 and not _NUMBERED.match(b["text"])
                and not _NUMBERED.match(a["text"]) and abs(b["y0"] - a["y1"]) < (a["y1"] - a["y0"]) * 0.8)

    blocks, last = [], None
    for n, ln in enumerate(lines):
        text = ln["text"]
        if ln.get("contents"):
            kind = "list"
        else:
            if _CONTENTS.search(text) or (ln["edge"] and (
                    _PAGE_NO.match(text) or edges[re.sub(r"\d+", "#", text)] >= repeat)):
                continue
            short = len(text) <= 90 and not text.endswith((".", ",", ";"))
            bold_run = near_bold(lines[n - 1] if n else None, ln) or near_bold(ln, lines[n + 1] if n + 1 < len(lines) else None)
            bold_heading = ln["bold"] and not bold_run and not text[0].islower() and len(text.split()) <= 10
            if _BULLET.match(text) and not _NUMBERED.match(text):
                kind = "list"
            elif short and (_NUMBERED.match(text) or (re.search(r"[A-Za-z]{3}", text) and sum(c.isalpha() for c in text) > len(text) * 0.6)) and (
                    ln["size"] >= body * 1.15 or bold_heading or _NUMBERED.match(text)):
                kind = "heading"
            else:
                kind = "paragraph"

        prev = blocks[-1] if blocks else None
        near = last and ln["page"] == last["page"] and ln["y0"] - last["y1"] < (last["y1"] - last["y0"]) * 0.8
        if prev and kind == "paragraph" and prev["kind"] in ("paragraph", "list") and near:  # never across pages
            prev["text"] = (prev["text"][:-1] + text) if re.search(r"[a-z]-$", prev["text"]) and text[0].islower() \
                else prev["text"] + " " + text
        else:
            level = 2 if ln["size"] >= body * 1.3 else 3
            blocks.append({"kind": kind, "text": text, "page": ln["page"],
                           **({"level": level} if kind == "heading" else {})})
        last = ln
    return _join_numbers(blocks)


def _join_numbers(blocks: list[dict]) -> list[dict]:
    """Join a section number on its own line to the title after it."""
    out = []
    for block in blocks:
        prev = out[-1] if out else None
        if prev and prev["kind"] == block["kind"] == "heading" and _BARE.match(prev["text"]):
            prev["text"] += " " + block["text"]
        else:
            out.append(block)
    return out


def _starts(blocks, chapters) -> list[int]:
    """Block index where each chapter begins: its title on its first page, else that page's first block."""
    starts, floor = [], 0
    for chapter in chapters:
        page, title = chapter.get("page_start") or 1, _norm(chapter.get("title", ""))[:24]
        on_page = [i for i in range(floor, len(blocks)) if blocks[i]["page"] >= page]
        if not on_page:
            starts.append(len(blocks))
            continue
        first = on_page[0]
        match = next((i for i in on_page if blocks[i]["page"] == page and title
                      and _norm(blocks[i]["text"]).startswith(title)), first)
        starts.append(match)
        floor = match
    return starts


def apply(path, chapters: list[dict]) -> int:
    """Add blocks to chapters in place. A chapter keeps its old text if words would be lost."""
    import fitz

    with fitz.open(str(path)) as doc:
        blocks = pdf_blocks(doc)
    if not blocks:
        return 0
    starts = _starts(blocks, chapters) + [len(blocks)]
    if starts:
        starts[0] = next((i for i, b in enumerate(blocks) if b["page"] >= (chapters[0].get("page_start") or 1)), 0)
    changed = 0
    for n, chapter in enumerate(chapters):
        part = [dict(b) for b in blocks[starts[n]:starts[n + 1]]]
        old_words = len(chapter.get("text", "").split())
        if not part or sum(len(b["text"].split()) for b in part) < old_words * 0.85:
            continue
        position = 0
        for block in part:
            block["start"], block["count"] = position, len(tts.split_sentences(block["text"]))
            position += block["count"]
        chapter["blocks"] = part
        chapter["segments"] = [{"page": b["page"], "text": b["text"]} for b in part]
        chapter["text"] = "\n\n".join(b["text"] for b in part)
        changed += 1
    return changed
