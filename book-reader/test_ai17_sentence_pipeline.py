"""AI17 phases 1-2: traceable items and grouping (no model download needed)."""

import numpy as np

import relationship_detector as detector
import sentence_parser

BOOK = {"id": "b", "title": "Physics", "chapters": [{
    "title": "UNIT 3 HEAT MEASUREMENT", "page_start": 51,
    "sentences": ["3.1 Heat Capacity", "Heat capacity is the heat needed to raise temperature by one kelvin.",
                  "(i) solids", "(ii) liquids"]
                 + [f"Heat sentence number {n} about warming bodies in the laboratory." for n in range(8)]
                 + [f"Viscosity sentence number {n} about thick flowing fluids and drag." for n in range(8)],
    "sentence_pages": [51] * 12 + [52] * 8}]}


def fake_embed(texts):
    return np.array([[0.0, 1.0] if "Viscosity" in t else [1.0, 0.0] for t in texts])


def main():
    items = sentence_parser.parse_chapter(BOOK, 0)
    assert [i["id"] for i in items] == [i["id"] for i in sentence_parser.parse_chapter(BOOK, 0)]
    assert len({i["id"] for i in items}) == len(items) == 20
    assert [i["kind"] for i in items[:4]] == ["heading", "sentence", "list", "list"]
    assert items[1]["heading"] == "3.1 Heat Capacity" and items[-1]["page"] == 52
    assert items[0]["prev"] is None and items[1]["prev"] == items[0]["id"]

    for embed in (None, fake_embed):
        groups = detector.group_items(items, embed)
        assert [i["id"] for g in groups for i in g] == [i["id"] for i in items]  # nothing lost
    assert any(g[0]["text"].startswith("Viscosity") for g in detector.group_items(items, fake_embed))
    pairs = detector.related_pairs(items, fake_embed)
    assert pairs and all(b["position"] - a["position"] >= 5 for _, a, b in pairs)
    print("AI17 SENTENCE PIPELINE TESTS PASSED")


if __name__ == "__main__":
    main()
