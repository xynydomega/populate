"""Qwen Memory QM1: notes save and reload, bad notes rejected, search finds nested aspects."""

import tempfile
from pathlib import Path

import notes


def note(name, **changes):
    base = {
        "name": name,
        "definition": f"{name} definition.",
        "attributes": [{"name": "collecting", "behaviours": ["gathers data"]}],
        "purpose": "To understand data.",
        "relationships": ["data"],
        "source": f"{name} definition.",
        "date": "2026-12-25",
        "verified": False,
    }
    base.update(changes)
    return base


def rejected(path, data, root):
    try:
        notes.save_note(path, data, root)
    except ValueError:
        return True
    return False


def main():
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        parent = ["Maths", "Statistics"]
        child = parent + ["Descriptive statistics"]
        assert rejected(child, note("Descriptive statistics"), root)  # no parent yet
        notes.save_note(parent, note("Statistics"), root)
        notes.save_note(child, note("Descriptive statistics"), root)
        assert notes.load_note(parent, root) == note("Statistics")
        assert notes.load_note(["Maths", "Algebra"], root) is None

        assert rejected(parent, note("Statistics", source=""), root)
        assert rejected(parent, note("Statistics", verified="yes"), root)
        assert rejected(parent, note("Statistics", date="12-25"), root)
        assert rejected(parent, note("Statistics", attributes=["x"]), root)
        assert rejected(parent, note("Other"), root)  # name and path differ
        assert rejected(["..", ".."], note(".."), root)  # no escaping the tree

        hits = notes.search("What is descriptive statistics?", root)
        assert [h["name"] for h in hits] == ["Descriptive statistics", "Statistics"]
        assert hits[0]["path"] == ["maths", "statistics", "descriptive-statistics"]
        assert notes.search("What is matter?", root) == []

        (root / "maths" / "statistics" / "concept.json").write_text("{broken", encoding="utf-8")
        assert [e["name"] for e in notes.build_index(root)] == ["Descriptive statistics"]

    print("QM1 NOTE TREE TESTS PASSED")


if __name__ == "__main__":
    main()
