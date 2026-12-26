"""AI17 phase 2: group related sentences. Every item lands in exactly one group.

Without an embed function: headings and size only (the baseline).
With one: also split where the meaning changes, and link related sentences that are far apart.
"""

import json
import sys
import time
from pathlib import Path

import numpy as np

MAX_GROUP, MIN_GROUP, WINDOW = 25, 5, 3


def group_items(items: list[dict], embed=None, threshold: float = 0.35) -> list[list[dict]]:
    vectors = embed([i["text"] for i in items]) if embed and items else None
    groups, current = [], []
    for n, item in enumerate(items):
        has_body = any(i["kind"] != "heading" for i in current)  # a contents list is not many groups
        split = bool(current) and ((item["kind"] == "heading" and has_body) or len(current) >= MAX_GROUP)
        if not split and vectors is not None and len(current) >= MIN_GROUP and item["kind"] == "sentence":
            before = vectors[max(0, n - WINDOW):n].mean(0)
            after = vectors[n:n + WINDOW].mean(0)
            norm = np.linalg.norm(before) * np.linalg.norm(after)
            split = norm > 0 and float(before @ after / norm) < threshold
        if split:
            groups.append(current)
            current = []
        current.append(item)
    return groups + [current] if current else groups


def related_pairs(items: list[dict], embed, top: int = 20, gap: int = 5) -> list[tuple[float, dict, dict]]:
    """Most similar sentences that are at least `gap` apart (neighbours alone would miss them)."""
    real = [i for i in items if i["kind"] == "sentence" and len(i["text"]) > 40]
    if len(real) < 2:
        return []
    vectors = embed([i["text"] for i in real])
    scores = vectors @ vectors.T
    found = [(float(scores[a, b]), real[a], real[b])
             for a in range(len(real)) for b in range(a + 1, len(real))
             if real[b]["position"] - real[a]["position"] >= gap and real[a]["text"] != real[b]["text"]]
    return sorted(found, key=lambda f: -f[0])[:top]


def report(book_part: str = "phy101", chapter_part: str = "heat measurement") -> Path:
    """Write a readable comparison for one unit, to check against the original book."""
    import db
    import semantic_helper
    import sentence_parser

    book = next(b for b in db.all_books() if book_part in b.get("title", "").lower())
    index = next(i for i, c in enumerate(book["chapters"]) if chapter_part in c.get("title", "").lower())
    items = sentence_parser.parse_chapter(book, index)
    semantic_helper.download()
    start = time.perf_counter()
    grouped = group_items(items, semantic_helper.embed)
    pairs = related_pairs(items, semantic_helper.embed)
    seconds = time.perf_counter() - start
    baseline = group_items(items)

    lines = [f"{book['title']} | {book['chapters'][index]['title']}",
             f"items {len(items)} | " + ", ".join(f"{k} {sum(i['kind'] == k for i in items)}"
                                                  for k in ("heading", "list", "sentence")),
             f"groups: baseline {len(baseline)}, with MiniLM {len(grouped)} | MiniLM time {seconds:.1f}s",
             "", "== RELATED SENTENCES FAR APART =="]
    for score, a, b in pairs:
        lines += [f"{score:.2f}", f"  p{a['page']}: {a['text']}", f"  p{b['page']}: {b['text']}"]
    lines += ["", "== GROUPS (MiniLM) =="]
    for number, group in enumerate(grouped, 1):
        lines += ["", f"--- group {number} (p{group[0]['page']}-{group[-1]['page']})"]
        lines += [f"[{i['kind'][0]} p{i['page']} {i['id']}] {i['text']}" for i in group]

    out = Path(__file__).parent / "data" / "extracts"
    out.mkdir(parents=True, exist_ok=True)
    target = out / "unit_report.txt"
    target.write_text("\n".join(lines), encoding="utf-8")
    (out / "unit_groups.json").write_text(json.dumps(grouped, ensure_ascii=False, indent=1), encoding="utf-8")
    print("\n".join(lines[:3]))
    return target


if __name__ == "__main__":
    print(report(*sys.argv[1:]))
