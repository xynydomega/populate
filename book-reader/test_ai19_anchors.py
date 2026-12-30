"""AI19 phase 1: book anchors link placed components to exact source fragments."""

import json
import tempfile
from pathlib import Path

import anchors
import component_placer
import notes


def make_item(id_, text, heading, page=51):
    return {"id": id_, "text": text, "kind": "sentence", "heading": heading,
            "book": "Physics", "chapter": "Unit 3", "position": 0, "page": page,
            "prev": None, "next": None}


def make_record(components):
    return {"key": "k", "components": components}


def main():
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp) / "notes"
        record = make_record([{
            "kind": "definition",
            "text": "Heat capacity is the heat needed to raise temperature by one kelvin.",
            "sentence_ids": ["s1"],
        }])
        items = [make_item("s1", "Heat capacity is the heat needed to raise temperature by one kelvin.", "Heat Capacity", 51)]
        by_id = {i["id"]: i for i in items}

        s = component_placer.place([record], items, root=root, subject="Physics")
        assert s["created"] == 1

        anchor_path = root / "_anchors" / "anchors.jsonl"
        assert anchor_path.exists(), "anchor file missing"
        rows = [json.loads(l) for l in anchor_path.read_text(encoding="utf-8").splitlines() if l.strip()]
        assert len(rows) == 1
        a = rows[0]
        assert a["note_path"] == ["Physics", "Heat Capacity"]
        assert a["component_kind"] == "definition"
        assert a["fragment"]["sentence_id"] == "s1"
        assert a["fragment"]["page"] == 51
        assert a["fragment"]["text"].startswith("Heat capacity")
        text = a["fragment"]["text"]
        s0, s1i = a["fragment"]["start"], a["fragment"]["end"]
        assert 0 <= s0 < s1i <= len(text)
        assert text[s0:s1i].casefold() == a["component_text"].casefold()[: (s1i - s0)]

        # idempotent: rerun does not duplicate
        component_placer.place([record], items, root=root, subject="Physics")
        rows2 = [json.loads(l) for l in anchor_path.read_text(encoding="utf-8").splitlines() if l.strip()]
        assert len(rows2) == 1

        # direct record_anchors idempotency
        n = anchors.record_anchors(["Physics", "Heat Capacity"], notes.load_note(["Physics", "Heat Capacity"], root)["ai17_components"], by_id, root)
        assert n == 0

        # phase 2: two-way lookup
        note_anchors = anchors.anchors_for_note(["Physics", "Heat Capacity"], root)
        assert len(note_anchors) == 1
        assert note_anchors[0]["fragment"]["sentence_id"] == "s1"
        frag_anchors = anchors.notes_for_fragment("s1", root)
        assert len(frag_anchors) == 1
        assert frag_anchors[0]["note_path"] == ["Physics", "Heat Capacity"]
        try:
            anchors.anchors_for_note(["Physics", "Missing"], root)
            assert False, "missing note should fail"
        except ValueError:
            pass
        try:
            anchors.notes_for_fragment("missing", root)
            assert False, "missing fragment should fail"
        except ValueError:
            pass

        # phase 3: chat anchor
        n2 = anchors.record_chat_anchor(["Physics", "Heat Capacity"], 7, "user",
                                        "What is heat capacity?", "concept", "heat capacity",
                                        root=root, chat_id="chat123")
        assert n2 == 1
        n2b = anchors.record_chat_anchor(["Physics", "Heat Capacity"], 7, "user",
                                         "What is heat capacity?", "concept", "heat capacity",
                                         root=root, chat_id="chat123")
        assert n2b == 0
        chat_hits = anchors.notes_for_fragment("chat:chat123:7:user", root)
        assert len(chat_hits) == 1
        assert chat_hits[0]["fragment"]["type"] == "chat"
        assert chat_hits[0]["fragment"]["turn_id"] == 7
        assert chat_hits[0]["fragment"]["message_role"] == "user"
        assert chat_hits[0]["fragment"]["start"] >= 0
        assert chat_hits[0]["fragment"]["end"] > chat_hits[0]["fragment"]["start"]

    print("AI19 ANCHORS TESTS PASSED")


if __name__ == "__main__":
    main()
