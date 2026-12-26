"""AI17 phase 1: turn a book chapter into traceable items (heading, list item or sentence)."""

import hashlib
import re

import tts

_HEADING = re.compile(r"^(\d+(\.\d+)+|\d+\.0|UNIT \d+|MODULE \d+)\b")
_LIST = re.compile(r"^(\(?([ivx]{1,4}|[a-z]|\d{1,2})[.)]\s|[•\u25aa\u2022\uf0b7-]\s)", re.I)


def kind_of(text: str) -> str:
    if _HEADING.match(text) and len(text) <= 90 and not text.endswith((".", "?", "!")):
        return "heading"
    return "list" if _LIST.match(text) else "sentence"


def parse_chapter(book: dict, chapter_index: int) -> list[dict]:
    chapter = book["chapters"][chapter_index]
    sentences = chapter.get("sentences") or tts.split_sentences(chapter.get("text", ""))
    pages = chapter.get("sentence_pages") or []
    items, heading = [], chapter.get("title", "")
    for position, raw in enumerate(sentences):
        text = " ".join(raw.split())
        if not text:
            continue
        kind = kind_of(text)
        if kind == "heading":
            heading = text
        key = f"{book.get('id')}|{chapter_index}|{position}|{text}"
        items.append({
            "id": hashlib.sha1(key.encode("utf-8")).hexdigest()[:12],
            "text": text, "kind": kind, "heading": heading,
            "book": book.get("title", ""), "chapter": chapter.get("title", ""),
            "position": position,
            "page": pages[position] if position < len(pages) else chapter.get("page_start"),
        })
    for i, item in enumerate(items):
        item["prev"] = items[i - 1]["id"] if i else None
        item["next"] = items[i + 1]["id"] if i + 1 < len(items) else None
    return items
