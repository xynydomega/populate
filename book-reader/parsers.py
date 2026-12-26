import re
from pathlib import Path

import blocks

CHAPTER_RE = re.compile(
    r"^[ \t]*(?:chapter|part|book|section|prologue|epilogue|introduction|preface|foreword|afterword|acknowledg\w*)"
    r"[ \t]*(?:[0-9]+|[ivxlcdm]{1,8}|[a-z]{1,12})?[ \t]*[:.\-—']*?[ \t]+\S.*$",
    re.IGNORECASE | re.MULTILINE,
)
MD_HEADING_RE = re.compile(r"^[ \t]{0,3}#{1,3}[ \t]+(.+)$", re.MULTILINE)
# major structural headings for synthetic outline → chapter boundaries
_MAJOR_SYNTH_RE = re.compile(
    r"^(?:"
    r"(?:module|unit|chapter|part|book)\s+[\dIVXLC]+"
    r"|\d+\.0\b"  # 3.0 / 4.0 top-level numbered sections
    r"|(?:introduction|preface|prologue|epilogue|contents|summary|conclusion|"
    r"acknowledg\w*|references|appendix|assessment|index|glossary|"
    r"self assessment\w*|answer to\w*)\b"
    r")",
    re.IGNORECASE,
)
MIN_CHAPTER_CHARS = 40
MAX_CHAPTER_CHARS = 90_000

_MOJIBAKE = [
    ("â€™", "\u2019"),
    ("â€œ", "\u201c"),
    ("â€˜", "\u2018"),
    ("Ã©", "é"), ("Ã¨", "è"), ("Ãª", "ê"), ("Ã´", "ô"),
    ("Ã¼", "ü"), ("Ã§", "ç"), ("Ã ", "à"),
]


_BULLET_LINE = re.compile(r"(?m)^[ \t]*(?:[\ufffd\u2022\u25aa\u25ab\u25b8\u25cf\u25a0\ue000-\uf8ff][ \t]*)+$")
_BULLET_INLINE = re.compile(r"(?<=[ \t])[\ufffd\ue000-\uf8ff](?=[ \t])")
_JUNK_GLYPH = re.compile(r"[\ufffd\ue000-\uf8ff]")


def _repair_text(text: str) -> str:
    text = text.replace("\u00a0", " ")
    text = _BULLET_LINE.sub("\u2022", text)
    text = _BULLET_INLINE.sub("\u2022", text)
    text = _JUNK_GLYPH.sub("", text)
    for bad, good in _MOJIBAKE:
        if bad in text:
            text = text.replace(bad, good)
    return re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]", "", text)


def _clean_text(text: str) -> str:
    text = text.replace(chr(0xFEFF), "").replace(chr(0x200B), "")
    text = _repair_text(text)
    text = re.sub(r"\r\n?", "\n", text)
    text = re.sub(r"(\w)-[ \t]*\n[ \t]*(\w)", r"\1-\2", text)
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def _bad_heading_title(title: str) -> bool:
    """Reject CHAPTER_RE matches that are mid-sentence body text, not headings."""
    t = title.strip()
    if not t or len(t) > 60:
        return True
    if t[-1] in ",;:\u2014-":
        return True
    if re.search(r"\.\s", t):
        return True
    if t[:1].islower():
        return True
    return False


def _split_by_headings(text: str, with_spans: bool = False) -> list[dict]:
    matches = []
    for m in CHAPTER_RE.finditer(text):
        first_line = text[m.start():].split("\n", 1)[0].strip()[:120]
        if _bad_heading_title(first_line):
            continue
        matches.append(m)
    if len(matches) < 2:
        return []
    chapters = []
    preamble = text[: matches[0].start()].strip()
    if len(preamble) >= MIN_CHAPTER_CHARS:
        ch = {"title": "Beginning", "text": _clean_text(preamble)}
        if with_spans:
            ch.update(_start=0, _end=matches[0].start(), _strip=False)
        chapters.append(ch)
    for i, m in enumerate(matches):
        start = m.start()
        end = matches[i + 1].start() if i + 1 < len(matches) else len(text)
        body = text[start:end].strip()
        first_line = body.split("\n", 1)[0].strip()[:120]
        body_text = _clean_text(body[len(first_line):])
        if len(body_text) < MIN_CHAPTER_CHARS and chapters:
            chapters[-1]["text"] = _clean_text(chapters[-1]["text"] + "\n\n" + body)
            if with_spans:
                chapters[-1]["_end"] = end
            continue
        ch = {"title": first_line or f"Chapter {i + 1}", "text": body_text}
        if with_spans:
            ch.update(_start=start, _end=end, _strip=True)
        chapters.append(ch)
    return [c for c in chapters if c["text"]]


def _chunk_text(text: str, title_prefix: str = "Part", words_per_chunk: int = 1200) -> list[dict]:
    paragraphs = [p.strip() for p in text.split("\n") if p.strip()]
    if not paragraphs:
        return []
    chunks = []
    current: list[str] = []
    count = 0
    for para in paragraphs:
        current.append(para)
        count += len(para.split())
        if count >= words_per_chunk:
            chunks.append({"title": f"{title_prefix} {len(chunks) + 1}", "text": "\n\n".join(current)})
            current, count = [], 0
    if current:
        chunks.append({"title": f"{title_prefix} {len(chunks) + 1}", "text": "\n\n".join(current)})
    return chunks


def _parse_txt(path: Path) -> list[dict]:
    for enc in ("utf-8-sig", "utf-8", "cp1252", "latin-1"):
        try:
            text = path.read_text(encoding=enc)
            break
        except (UnicodeDecodeError, UnicodeError):
            continue
    else:
        text = path.read_bytes().decode("utf-8", errors="replace")
    text = _clean_text(text)
    if not text:
        return [{"title": "Full text", "text": ""}]
    if path.suffix.lower() in {".md", ".markdown"}:
        matches = list(MD_HEADING_RE.finditer(text))
        if len(matches) >= 2:
            chapters = []
            preamble = text[: matches[0].start()].strip()
            if len(preamble) >= MIN_CHAPTER_CHARS:
                chapters.append({"title": "Beginning", "text": preamble})
            for i, m in enumerate(matches):
                start = m.start()
                end = matches[i + 1].start() if i + 1 < len(matches) else len(text)
                title = m.group(1).strip()[:120]
                body = _clean_text(text[start:end][m.end() - m.start():])
                chapters.append({"title": title, "text": body})
            return [c for c in chapters if c["text"]]
    return _split_by_headings(text) or _chunk_text(text, title_prefix="Part")


def _parse_html(path: Path) -> list[dict]:
    """Extract readable chapters from an HTML file (B9)."""
    from lxml import html as lxml_html

    raw = path.read_bytes()
    for enc in ("utf-8-sig", "utf-8", "cp1252", "latin-1"):
        try:
            doc_text = raw.decode(enc)
            break
        except (UnicodeDecodeError, UnicodeError):
            continue
    else:
        doc_text = raw.decode("utf-8", errors="replace")

    try:
        doc = lxml_html.fromstring(doc_text)
    except Exception:
        doc = None
    if doc is None:
        text = _clean_text(re.sub(r"<[^>]+>", " ", doc_text))
        return _split_by_headings(text) or _chunk_text(text, title_prefix="Part")

    # drop non-content elements before extracting text
    for bad in doc.xpath(
        "//script|//style|//nav|//header|//footer|//aside|//form|//iframe|//noscript"
    ):
        bad.drop_tree()

    # heading-based chapters: h1–h6 marks a boundary when there are >= 2
    headings = doc.xpath("//h1|//h2|//h3|//h4|//h5|//h6")
    chapters: list[dict] = []
    _BLOCK = {
        "p", "div", "li", "td", "th", "blockquote", "pre",
        "section", "article", "ul", "ol", "table", "figure", "figcaption",
    }
    if len(headings) >= 2:
        # document-order walk; text taken only from leaf blocks (no nesting duplicates)
        body_elems = [
            el for el in doc.iter()
            if el.tag
            and isinstance(el.tag, str)
            and el.tag.lower()
            not in {
                "h1", "h2", "h3", "h4", "h5", "h6",
                "html", "head", "body", "meta", "title", "link",
            }
        ]
        current_title = None
        current_parts: list[str] = []
        seen_heading = False
        for el in body_elems:
            tag = el.tag.lower()
            if tag in {"h1", "h2", "h3", "h4", "h5", "h6"}:
                if seen_heading and current_parts:
                    body = _clean_text("\n\n".join(current_parts))
                    if body:
                        chapters.append({"title": current_title or "Section", "text": body})
                current_title = (el.text_content() or "").strip()[:120] or "Section"
                current_parts = []
                seen_heading = True
                continue
            if tag in _BLOCK:
                # skip containers whose children are also blocks (they'd double-count)
                if any(
                    isinstance(c.tag, str) and c.tag.lower() in _BLOCK
                    for c in el.iterdescendants()
                ):
                    continue
                t = (el.text_content() or "").strip()
                if t:
                    current_parts.append(t)
        if seen_heading and current_parts:
            body = _clean_text("\n\n".join(current_parts))
            if body:
                chapters.append({"title": current_title or "Section", "text": body})

    if not chapters:
        # no usable heading structure -> plain text and existing splitters
        text = _clean_text(doc.text_content() or "")
        if not text:
            return [{"title": "Full text", "text": ""}]
        return _split_by_headings(text) or _chunk_text(text, title_prefix="Part")

    # merge tiny fragments like parse_book does for other formats
    merged: list[dict] = []
    for ch in chapters:
        text = ch["text"].strip()
        if not text:
            continue
        if merged and len(text) < MIN_CHAPTER_CHARS:
            merged[-1]["text"] = _clean_text(merged[-1]["text"] + "\n\n" + text)
        else:
            merged.append({"title": ch["title"], "text": text})
    return merged or [{"title": "Full text", "text": _clean_text(doc.text_content() or "")}]


def _parse_epub(path: Path) -> list[dict]:
    from ebooklib import ITEM_DOCUMENT, epub
    from lxml import etree

    book = epub.read_epub(str(path))
    meta_title = None
    titles = book.get_metadata("DC", "title")
    if titles:
        meta_title = str(titles[0][0]).strip() or None

    chapters = []
    for item in book.get_items_of_type(ITEM_DOCUMENT):
        raw = item.get_content()
        try:
            root = etree.HTML(raw)
        except Exception:
            continue
        if root is None:
            continue
        heading = root.xpath("//h1[1]|//h2[1]|//h3[1]")
        title = heading[0].text_content().strip()[:120] if heading else (item.get_name() or "").split("/")[-1]
        blocks = []
        for el in root.xpath("//body//p|//body//li|//body//blockquote|//body//h4|//body//h5|//body//h6"):
            t = " ".join(el.itertext())
            t = re.sub(r"\s+", " ", t).strip()
            if t:
                blocks.append(t)
        text = "\n\n".join(blocks)
        if len(text) < MIN_CHAPTER_CHARS:
            continue
        if chapters and len(text) < 200 and chapters[-1]["text"]:
            continue
        chapters.append({"title": title or f"Section {len(chapters) + 1}", "text": text})

    if not chapters:
        raise ValueError("No readable text found in EPUB")
    return chapters, meta_title


def _join_pages(pages: list[tuple[int, str]]) -> tuple[str, list[tuple[int, int]]]:
    parts: list[str] = []
    offsets: list[tuple[int, int]] = []
    pos = 0
    for i, (pg, t) in enumerate(pages):
        if i:
            parts.append("\n\n")
            pos += 2
        offsets.append((pos, pg))
        parts.append(t)
        pos += len(t)
    return "".join(parts), offsets


def _page_at(offsets: list[tuple[int, int]], pos: int) -> int:
    page = offsets[0][1]
    for off, pg in offsets:
        if off > pos:
            break
        page = pg
    return page


def _slice_segments(
    full: str, offsets: list[tuple[int, int]], start: int, end: int, strip_first: bool
) -> list[dict]:
    bounds = [start] + [off for off, _ in offsets if start < off < end] + [end]
    segs: list[dict] = []
    for i, (a, b) in enumerate(zip(bounds, bounds[1:])):
        piece = full[a:b]
        if i == 0 and strip_first:
            nl = piece.find("\n")
            piece = piece[nl + 1:] if nl >= 0 else ""
        piece = _clean_text(piece)
        if piece:
            segs.append({"page": _page_at(offsets, a), "text": piece})
    return segs


def _pageless(s: str) -> str:
    return re.sub(r"\s*[-\u2013\u2014]?\s*\d{1,4}\s*[-\u2013\u2014]?\s*$", "", s).strip()


_PAGE_EDGE_RE = re.compile(
    r"^(?:"
    r"[-\u2013\u2014]?\s*\d{1,4}\s*[-\u2013\u2014]?"
    r"|[Pp]age\s+\d{1,4}(?:\s*(?:of|/)\s*\d{1,4})?"
    r"|[ivxlcdm]{2,7}"
    r"|[IVXLCDM]{2,7}"
    r")$"
)


def _strip_page_numbers(pages: list[tuple[int, str]]) -> list[tuple[int, str]]:
    out = []
    for pg, t in pages:
        lines = t.splitlines()
        if len(lines) > 1 and _PAGE_EDGE_RE.match(lines[0].strip()):
            lines = lines[1:]
        if len(lines) > 1 and _PAGE_EDGE_RE.match(lines[-1].strip()):
            lines = lines[:-1]
        out.append((pg, "\n".join(lines)))
    return out


def _strip_repeated_lines(pages: list[tuple[int, str]]) -> list[tuple[int, str]]:
    if len(pages) < 10:
        return pages
    counts: dict[str, int] = {}
    for _, t in pages:
        seen: set[str] = set()
        for line in t.splitlines():
            key = _pageless(line.strip())
            if 3 <= len(key) <= 60 and key not in seen:
                seen.add(key)
                counts[key] = counts.get(key, 0) + 1
    thresh = max(10, int(len(pages) * 0.25))
    junk = {s for s, c in counts.items() if c >= thresh}
    if not junk:
        return pages
    out = []
    for pg, t in pages:
        kept = [l for l in t.splitlines() if _pageless(l.strip()) not in junk]
        out.append((pg, _clean_text("\n".join(kept))))
    return out


def _toc_entries(toc: list, page_count: int) -> list[tuple[int, str, int]]:
    if not toc:
        return []
    entries = [
        (int(lvl), str(title).strip(), int(pg))
        for lvl, title, pg in toc
        if 1 <= int(pg) <= page_count and str(title).strip()
    ]
    entries.sort(key=lambda e: (e[2], e[0]))
    return entries if len(entries) >= 2 else []


_DOT_LEADER = re.compile(r"\.{3,}")
MIN_CHILD_CHARS = 10_000

_JUNK_LABELS = {
    "unit structure",
    "self-assessment exercise",
    "self-assessment exercises",
    "self-assessment question",
    "self-assessment questions",
    "reflective thinking",
    "ice breaker",
}


def _norm_title(s: str) -> str:
    s = s.replace("\u2014", "-").replace("\u2013", "-").replace("\u2212", "-")
    return re.sub(r"\s+", " ", s).strip().casefold().rstrip(" .:")


def _is_junk_entry(title: str, lvl: int) -> bool:
    s = title.strip()
    if s.endswith("?"):
        return True
    if re.match(r"^\d{1,2}\.\s", s) and len(s) > 45:
        return True
    if lvl >= 2 and _norm_title(s) in _JUNK_LABELS:
        return True
    return False


def _page_has_heading(page_text: str, title: str) -> bool:
    t = _norm_title(title)
    if len(t) < 8:
        return True
    hay = _norm_title(page_text)
    return t in hay or t[:40] in hay


def _strip_heading_lines(text: str, titles: list[str | None]) -> str:
    want = {t for t in (_norm_title(x) for x in titles) if t}
    if not want:
        return text
    return "\n".join(l for l in text.splitlines() if _norm_title(l) not in want)


def _split_by_outline(
    entries: list[tuple[int, str, int]], pages: list[tuple[int, str]], page_count: int,
    cand_by_page: dict[int, list[str]] | None = None,
) -> list[dict]:
    # sanitize: drop dot-leader TOC junk, junk bookmarks (questions/labels),
    # then cross-check remaining boundaries against actual page text (text
    # match, or a visual heading region match when layout ran)
    step = [e for e in entries if not _DOT_LEADER.search(e[1])]
    if len(step) >= 2:
        entries = step
    step = [e for e in entries if not _is_junk_entry(e[1], e[0])]
    if len(step) >= 2:
        entries = step
    page_text = dict(pages)
    cand_by_page = cand_by_page or {}

    def _verified(e: tuple[int, str, int]) -> bool:
        if e[0] < 2:
            return True
        if _page_has_heading(page_text.get(e[2], ""), e[1]):
            return True
        return _candidate_has_heading(cand_by_page.get(e[2], []), e[1])

    verified = [e for e in entries if _verified(e)]
    if len(verified) >= 2 and len(verified) * 2 >= len(entries):
        entries = verified

    size_of = {pg: len(t) for pg, t in pages}

    def span_size(a: int, b: int) -> int:
        return sum(n for pg, n in size_of.items() if a <= pg <= b)

    roots: list[dict] = []
    stack: list[dict] = []
    for lvl, title, pg in entries:
        node = {"level": lvl, "title": title or f"Page {pg}", "start": pg, "children": []}
        while stack and stack[-1]["level"] >= lvl:
            stack.pop()
        (stack[-1]["children"] if stack else roots).append(node)
        stack.append(node)

    chapters: list[dict] = []

    def chapter_from(node: dict, start: int, end: int, ancestors: list[str]) -> dict | None:
        segs = [{"page": pg, "text": t} for pg, t in pages if start <= pg <= end]
        if not segs:
            return None
        titles = ancestors + [node["title"]]
        segs = [
            {"page": s["page"], "text": _strip_heading_lines(s["text"], titles)}
            for s in segs
        ]
        segs = [s for s in segs if s["text"].strip()]
        if not segs:
            return None
        return {
            "title": node["title"][:120],
            "level": node["level"],
            "section": ancestors[-1] if ancestors else None,
            "text": "\n\n".join(s["text"] for s in segs),
            "segments": segs,
            "page_start": start,
            "page_end": end,
        }

    def emit(node: dict, start: int, end: int, ancestors: list[str]) -> None:
        kid_ranges: list[tuple[dict, int, int]] = []
        for i, k in enumerate(node["children"]):
            k_end = node["children"][i + 1]["start"] - 1 if i + 1 < len(node["children"]) else end
            k_end = min(k_end, end)
            if k["start"] > k_end:
                continue
            kid_ranges.append((k, k["start"], k_end))
        size = span_size(start, end)
        descend = (
            size > MAX_CHAPTER_CHARS
            and kid_ranges
            and max(span_size(a, b) for _, a, b in kid_ranges) >= MIN_CHILD_CHARS
        )
        if not descend:
            ch = chapter_from(node, start, end, ancestors)
            if ch:
                chapters.append(ch)
            return
        fk, fs, fe = kid_ranges[0]
        kid_ranges[0] = (fk, min(start, fs), fe)
        for k, a, b in kid_ranges:
            emit(k, a, b, ancestors + [node["title"]])

    for i, r in enumerate(roots):
        r_end = roots[i + 1]["start"] - 1 if i + 1 < len(roots) else page_count
        emit(r, r["start"], r_end, [])

    merged: list[dict] = []
    i = 0
    while i < len(chapters):
        ch = chapters[i]
        if len(ch["text"]) < MIN_CHAPTER_CHARS:
            if merged and merged[-1].get("section") == ch.get("section"):
                merged[-1]["text"] = _clean_text(merged[-1]["text"] + "\n\n" + ch["text"])
                merged[-1]["segments"].extend(ch["segments"])
                merged[-1]["page_end"] = ch["page_end"]
                i += 1
                continue
            if i + 1 < len(chapters):
                nxt = chapters[i + 1]
                nxt["text"] = _clean_text(ch["text"] + "\n\n" + nxt["text"])
                nxt["segments"] = ch["segments"] + nxt["segments"]
                nxt["page_start"] = ch["page_start"]
                i += 1
                continue
        merged.append(ch)
        i += 1
    return [c for c in merged if c["text"]]


def _enrich_bare_titles(chapters: list[dict]) -> list[dict]:
    """Fix chapter titles that are just a number (2.0) by pulling the full
    heading line from the chapter text (e.g. '2.0 OBJECTIVES')."""
    for ch in chapters:
        t = ch.get("title") or ""
        if not re.match(r"^\d+\.\d+$", t):
            continue
        m = re.search(rf"(?m)^{re.escape(t)}[ \t]+(\S.*)$", ch.get("text") or "")
        if m:
            ch["title"] = f"{t} {m.group(1).strip()}"[:120]
    return chapters


def _cap_chapters(chapters: list[dict]) -> list[dict]:
    out: list[dict] = []
    for ch in chapters:
        if len(ch["text"]) <= MAX_CHAPTER_CHARS or not ch.get("segments"):
            out.append(ch)
            continue
        groups: list[list[dict]] = []
        cur: list[dict] = []
        size = 0
        for seg in ch["segments"]:
            cur.append(seg)
            size += len(seg["text"]) + 2
            if size >= MAX_CHAPTER_CHARS:
                groups.append(cur)
                cur, size = [], 0
        if cur:
            groups.append(cur)
        if len(groups) == 1:
            out.append(ch)
            continue
        total = len(groups)
        for k, g in enumerate(groups, 1):
            part = {
                "title": f"{ch['title']} ({k}/{total})",
                "text": "\n\n".join(s["text"] for s in g),
                "segments": g,
                "page_start": g[0]["page"],
                "page_end": g[-1]["page"],
            }
            if "level" in ch:
                part["level"] = ch["level"]
            if "section" in ch:
                part["section"] = ch["section"]
            out.append(part)
    return _enrich_bare_titles(out)


def _chunk_pages(pages: list[tuple[int, str]], words_per_chunk: int = 1200) -> list[dict]:
    chunks: list[dict] = []
    cur: list[tuple[int, str]] = []
    words = 0

    def flush() -> None:
        nonlocal cur, words
        if not cur:
            return
        chunks.append(
            {
                "title": f"Pages {len(chunks) + 1}",
                "text": "\n\n".join(t for _, t in cur),
                "segments": [{"page": p, "text": t} for p, t in cur],
                "page_start": cur[0][0],
                "page_end": cur[-1][0],
            }
        )
        cur, words = [], 0

    for pg, t in pages:
        cur.append((pg, t))
        words += len(t.split())
        if words >= words_per_chunk:
            flush()
    flush()
    return chunks


def _synthetic_entries(
    candidates: list[tuple[int, str, str]], pages: list[tuple[int, str]], page_count: int
) -> list[tuple[int, str, int]]:
    """Outline entries harvested from visual heading regions (Title/Section-header).

    candidates: (page, line_text, region_class) collected during layout parsing.
    Filters: length, page-number lines, junk labels, duplicates, and a minimum
    character gap between consecutive same-or-higher-level entries (prevents
    over-segmentation into micro-chapters).
    """
    entries: list[tuple[int, str, int]] = []
    seen: set[str] = set()
    for pg, text, cls in candidates:
        t = " ".join(str(text).split())[:120]
        if len(t) < 3 or _PAGE_EDGE_RE.match(t) or _is_junk_entry(t, 2):
            continue
        if not (1 <= pg <= page_count):
            continue
        key = _norm_title(t)
        if not key or key in seen:
            continue
        seen.add(key)
        entries.append((1 if cls == "Title" else 2, t, pg))
    entries.sort(key=lambda e: (e[2], e[0]))
    size_of = {pg: len(t) for pg, t in pages}
    kept: list[tuple[int, str, int]] = []
    for e in entries:
        if kept:
            gap = sum(n for p, n in size_of.items() if kept[-1][2] < p <= e[2])
            if gap < MIN_CHAPTER_CHARS and e[0] <= kept[-1][0]:
                continue
        kept.append(e)
    return kept if len(kept) >= 2 else []


def _candidate_has_heading(cands: list[str], title: str) -> bool:
    t = _norm_title(title)
    if len(t) < 8:
        return True
    for c in cands:
        nc = _norm_title(c)
        if nc and (t in nc or nc in t or t[:40] in nc):
            return True
    return False


def _looks_like_heading(s: str) -> bool:
    """Heuristic: does this single line look like a heading (not body prose)?"""
    if not s or len(s) > 70:
        return False
    if re.match(r"^(?:module|unit|chapter|part|book|section|prologue|epilogue|"
                r"introduction|preface|foreword|afterword|acknowledg\w*|summary|"
                r"conclusion|contents|objectives|references|assessment|"
                r"self assessment\w*|answer to\w*)\b", s, re.I):
        return True
    if re.match(r"^\d+\.\d+(?:\.\d+)*$", s):  # bare 3.0 / 3.3.1 number line
        return True
    if re.match(r"^\d+\.\d+(?:\.\d+)*\s+\S", s):  # 3.0 MAIN, 3.3.1 Spec...
        return True
    if re.match(r"^[A-Z][A-Z0-9\s:.\-']{2,60}$", s):  # ALL CAPS short
        return True
    return False


def _isolate_headings(text: str) -> str:
    """Wrap heading-like lines in blank lines so split_sentences treats them
    as their own paragraph (fixes 'heading glued to body on one line')."""
    lines = text.split("\n")
    out: list[str] = []
    i = 0
    while i < len(lines):
        s = lines[i].strip()
        if _looks_like_heading(s):
            # merge bare number line (3.0 / 3.1) with following title line
            if re.match(r"^\d+\.\d+(?:\.\d+)*$", s) and i + 1 < len(lines):
                nxt = lines[i + 1].strip()
                # title line: short, not a sentence (no period mid-string)
                if nxt and len(nxt) <= 70 and not re.search(r"[a-z]\.\s", nxt):
                    s = f"{s} {nxt}"
                    i += 1
            if out and out[-1].strip():
                out.append("")
            out.append(s)
            out.append("")
        else:
            out.append(lines[i])
        i += 1
    joined = "\n".join(out)
    return re.sub(r"\n{3,}", "\n\n", joined).strip()


def _page_with_layout(page, layout_mod) -> tuple[str, list[tuple[str, str]]]:
    """Extract one PDF page via text lines + visual regions (B1e).

    Returns (cleaned_page_text, headings) where headings is a list of
    (line_text, region_class) for lines inside Title/Section-header regions.
    Running header/footer lines (Page-header/Page-footer regions) are dropped.
    Heading lines are isolated with blank lines so they display on their own.
    """
    rgb = layout_mod.render_rgb(page)
    regions: list[dict] = []
    if rgb is not None:
        regions = layout_mod.detect(rgb)
    px = layout_mod.RENDER_DPI / 72.0
    lines: list[str] = []
    heads: list[tuple[str, str]] = []
    d = page.get_text("dict")
    for block in d.get("blocks", []):
        if block.get("type", 0) != 0:
            continue
        for line in block.get("lines", []):
            txt = "".join(span.get("text", "") for span in line.get("spans", []))
            if not txt.strip():
                continue
            bbox = line.get("bbox")
            cls = None
            if bbox and regions:
                pb = (bbox[0] * px, bbox[1] * px, bbox[2] * px, bbox[3] * px)
                cls = layout_mod.region_for_bbox(pb, regions)
            if cls in layout_mod.JUNK_REGIONS:
                continue
            if cls in layout_mod.HEADING_REGIONS:
                heads.append((" ".join(txt.split()), cls))
            lines.append(txt)
    # isolate heading lines (blank-line paragraphs) so they display on own line
    text = _isolate_headings(_clean_text("\n".join(lines)))
    return text, heads


OCR_WARNING = "Scanned PDF — no text found. Install Tesseract OCR to read it."


def _ocr_available() -> bool:
    try:
        import pytesseract

        pytesseract.get_tesseract_version()
        return True
    except Exception:
        return False


def _ocr_page(page) -> str:
    import pytesseract
    from PIL import Image

    pix = page.get_pixmap(dpi=150)
    img = Image.frombytes("RGB", (pix.width, pix.height), pix.samples)
    return pytesseract.image_to_string(img)


def _pdf_has_text_layer(doc, sample_n: int = 5) -> bool:
    for i in range(min(sample_n, doc.page_count)):
        if doc[i].get_text("text").strip():
            return True
    return False


def _parse_pdf(path: Path, progress=None) -> tuple[list[dict], int, str | None]:
    import fitz

    import layout as layout_mod

    doc = fitz.open(str(path))
    page_count = doc.page_count
    toc = doc.get_toc()
    warning: str | None = None
    use_ocr = False
    if not _pdf_has_text_layer(doc):
        if _ocr_available():
            use_ocr = True
        else:
            doc.close()
            return [{"title": "Scanned PDF", "text": OCR_WARNING}], page_count, OCR_WARNING
    use_layout = (not use_ocr) and layout_mod.available()
    pages: list[tuple[int, str]] = []
    candidates: list[tuple[int, str, str]] = []
    for page in doc:
        if use_ocr:
            try:
                t = _ocr_page(page)
            except Exception:
                t = ""
            if t.strip():
                pages.append((page.number + 1, _isolate_headings(_clean_text(t))))
        elif use_layout:
            text, heads = _page_with_layout(page, layout_mod)
            pg = page.number + 1
            if text.strip():
                pages.append((pg, text))
            for h_text, h_cls in heads:
                candidates.append((pg, h_text, h_cls))
        else:
            t = page.get_text("text")
            if t.strip():
                pages.append((page.number + 1, _isolate_headings(_clean_text(t))))
        if progress is not None:
            progress(page.number + 1, page_count)
    doc.close()
    if not pages:
        if use_ocr:
            return [{"title": "Scanned PDF", "text": OCR_WARNING}], page_count, OCR_WARNING
        raise ValueError("No extractable text in PDF (scanned images need OCR)")
    pages = _strip_repeated_lines(pages)
    pages = _strip_page_numbers(pages)

    # drop heading candidates that repeat across many pages (running heads
    # misclassified as Section-header would otherwise become fake split points)
    if candidates and page_count >= 10:
        pages_with: dict[str, set[int]] = {}
        for pg, text, _cls in candidates:
            pages_with.setdefault(_pageless(text), set()).add(pg)
        thresh = max(3, int(page_count * 0.10))
        repeated = {k for k, s in pages_with.items() if len(s) >= thresh}
        if repeated:
            candidates = [c for c in candidates if _pageless(c[1]) not in repeated]

    cand_by_page: dict[int, list[str]] = {}
    for pg, text, _cls in candidates:
        cand_by_page.setdefault(pg, []).append(text)

    entries = _toc_entries(toc, page_count)
    if entries:
        chapters = _cap_chapters(
            _split_by_outline(entries, pages, page_count, cand_by_page)
        )
        if chapters:
            return chapters, page_count, warning

    # Prefer visual outline (B1e synthetic) when layout found heading regions —
    # CHAPTER_RE false-positives on body text produce garbage titles.
    # Keep only major structural headings so we get chapters, not micro-sections.
    if candidates:
        synth = _synthetic_entries(candidates, pages, page_count)
        major = [e for e in synth if _MAJOR_SYNTH_RE.match(e[1])]
        if len(major) >= 2:
            synth = major
        if len(synth) >= 2:
            chapters = _cap_chapters(
                _split_by_outline(synth, pages, page_count, cand_by_page)
            )
            if chapters:
                return chapters, page_count, warning

    full, offsets = _join_pages(pages)
    chapters = []
    for ch in _split_by_headings(full, with_spans=True):
        start, end, strip_first = ch.pop("_start"), ch.pop("_end"), ch.pop("_strip")
        segs = _slice_segments(full, offsets, start, end, strip_first)
        ch["page_start"] = _page_at(offsets, start)
        ch["page_end"] = _page_at(offsets, max(start, end - 1))
        ch["segments"] = segs
        if segs:
            ch["text"] = "\n\n".join(s["text"] for s in segs)
        chapters.append(ch)
    chapters = [c for c in chapters if c["text"]]
    if chapters:
        return _cap_chapters(chapters), page_count, warning

    return _cap_chapters(_chunk_pages(pages)), page_count, warning


def _parse_docx(path: Path) -> list[dict]:
    import docx

    doc = docx.Document(str(path))
    chapters = []
    current_title = "Start"
    current_lines: list[str] = []

    def flush():
        nonlocal current_lines
        text = "\n\n".join(current_lines).strip()
        if text:
            chapters.append({"title": current_title, "text": text})
        current_lines = []

    for para in doc.paragraphs:
        t = para.text.strip()
        if not t:
            continue
        style = (para.style.name or "").lower() if para.style else ""
        if style.startswith("heading") or style == "title":
            flush()
            current_title = t[:120]
        else:
            current_lines.append(t)
    flush()

    if not chapters:
        raise ValueError("No readable text found in DOCX")
    return chapters


def parse_book(path: Path, progress=None) -> tuple[list[dict], dict]:
    suffix = path.suffix.lower()
    meta_title = None
    page_count = None
    warning = None
    if suffix == ".epub":
        result = _parse_epub(path)
        if isinstance(result, tuple):
            chapters, meta_title = result
        else:
            chapters = result
    elif suffix == ".pdf":
        chapters, page_count, warning = _parse_pdf(path, progress=progress)
    elif suffix == ".docx":
        chapters = _parse_docx(path)
    elif suffix in {".txt", ".md", ".markdown", ".text"}:
        chapters = _parse_txt(path)
    elif suffix in {".html", ".htm"}:
        chapters = _parse_html(path)
    else:
        raise ValueError(f"Unsupported format: {suffix or 'unknown'}")

    if not chapters:
        raise ValueError("Book appears to be empty")
    merged: list[dict] = []
    for ch in chapters:
        text = ch["text"].strip()
        if not text:
            continue
        if merged and len(text) < MIN_CHAPTER_CHARS:
            merged[-1]["text"] = _clean_text(merged[-1]["text"] + "\n\n" + text)
            if ch.get("segments"):
                merged[-1].setdefault("segments", []).extend(ch["segments"])
            if ch.get("page_end") is not None:
                merged[-1]["page_end"] = ch["page_end"]
        else:
            item = dict(ch)
            item["text"] = text
            item["title"] = ch["title"].strip() or f"Section {len(merged) + 1}"
            merged.append(item)
    if suffix == ".pdf" and not warning:  # BR20: headings, lists, paragraphs
        try:
            blocks.apply(path, merged)
        except Exception:
            pass  # keep the plain text if structure cannot be read
    meta = {"title": meta_title, "pages": page_count}
    if warning:
        meta["warning"] = warning
    return merged or [{"title": "Full text", "text": "Empty book"}], meta
