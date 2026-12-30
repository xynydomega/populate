"""AI18 phases 1-2: paths, parents, exact matching, nested aspects."""

import tempfile
from pathlib import Path
import numpy as np

import notes
import component_placer
import relationship_store


def make_item(id_, text, heading, page=51):
    return {"id": id_, "text": text, "kind": "sentence", "heading": heading,
            "book": "Physics", "chapter": "Unit 3", "position": 0, "page": page,
            "prev": None, "next": None}


def make_record(components):
    """Create a record with the given components (format expected by component_placer)."""
    return {"key": "k", "components": components}


def main():
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp) / "notes"

        # ---- phase 1: basic placement (exact match) ----
        # Create a record with one definition component
        record1 = make_record([{"kind": "definition",
                                "text": "Heat capacity is the heat needed to raise temperature by one kelvin.",
                                "sentence_ids": ["aaaa00000001"]}])
        items1 = [make_item("aaaa00000001", "Heat capacity is the heat needed to raise temperature by one kelvin.",
                         "Heat Capacity")]
        s1 = component_placer.place([record1], items1, root=root, subject="Physics")
        assert s1["created"] == 1, f"phase1 first: {s1}"
        assert notes.load_note(["Physics", "Heat Capacity"], root)

        # exact case-insensitive match reuses the note
        record2 = make_record([{"kind": "definition",
                                "text": "heat capacity definition.",
                                "sentence_ids": ["aaaa00000002"]}])
        items2 = [make_item("aaaa00000002", "heat capacity definition.", "heat capacity")]
        s2 = component_placer.place([record2], items2, root=root, subject="Physics")
        assert s2["matched"] == 1 and s2["created"] == 0, f"phase1 match: {s2}"
        assert notes.load_note(["Physics", "Heat Capacity"], root)

        # MiniLM hint recorded but no merge
        record3 = make_record([{"kind": "definition",
                                "text": "Heat capacities vary by material.",
                                "sentence_ids": ["aaaa00000003"]}])
        items3 = [make_item("aaaa00000003", "Heat capacities vary by material.", "Heat Capacities")]
        s3 = component_placer.place([record3], items3, root=root, subject="Physics",
                                     embed=lambda x: np.array([[1.0, 0.0] if "Capacit" in t else [0.0, 1.0] for t in x]))
        assert s3["matched"] == 0 and s3["created"] == 1 and s3["hints"] == 1, f"phase1 miniLM: {s3}"
        assert notes.load_note(["Physics", "Heat Capacities"], root)["possible_duplicate"]["similar_to"] == "Heat Capacity"
        assert len(notes.build_index(root)) == 2

        # rerun idempotent
        s4 = component_placer.place([record3], items3, root=root, subject="Physics",
                                     embed=lambda x: np.array([[1.0, 0.0] if "Capacit" in t else [0.0, 1.0] for t in x]))
        assert s4["created"] == 0 and s4["updated"] == 0 and s4["unchanged"] == 1, f"phase1 rerun: {s4}"

        # ---- phase 2: aspects are child notes; a heading named like an aspect nests under it ----
        rows = [("b1", "definition", "Heat capacity definition sentence.", "Heat Capacity"),
                ("b2", "aspect", "Specific Heat", "Heat Capacity"),
                ("b3", "aspect", "Latent Heat", "Heat Capacity"),
                ("b4", "definition", "Specific heat is per kilogram.", "Specific Heat"),
                ("b5", "aspect", "Molar Specific Heat", "Specific Heat")]
        record = make_record([{"kind": kind, "text": text, "sentence_ids": [i]} for i, kind, text, _ in rows])
        items = [make_item(i, text, heading) for i, _, text, heading in rows]
        first = component_placer.place([record], items, root=root, subject="Physics")
        assert first["aspects"] == 3, f"phase2 aspects: {first}"
        paths = {tuple(e["path"]) for e in notes.build_index(root)}
        assert ("physics", "heat-capacity", "specific-heat") in paths, paths
        assert ("physics", "heat-capacity", "latent-heat") in paths, paths
        assert ("physics", "heat-capacity", "specific-heat", "molar-specific-heat") in paths, paths
        again = component_placer.place([record], items, root=root, subject="Physics")
        assert again["created"] == 0 and again["updated"] == 0 and again["unchanged"] == 4, f"phase2 rerun: {again}"

        # ---- phase 3: refine, keep subjects apart, leave verified notes, go through AI17's save ----
        more = make_record([{"kind": "attribute", "text": "kelvin", "sentence_ids": ["c1"]}])
        more_items = [make_item("c1", "kelvin", "Latent Heat")]
        path = ["physics", "heat-capacity", "latent-heat"]
        before = notes.load_note(path, root)["ai17_components"]
        assert component_placer.place([more], more_items, root=root, subject="Physics")["updated"] == 1
        after = notes.load_note(path, root)
        assert len(after["ai17_components"]) == len(before) + 1  # added, not replaced
        assert component_placer.place([more], more_items, root=root, subject="Physics")["updated"] == 0

        other = component_placer.place([more], more_items, root=root, subject="Chemistry")
        assert other["created"] == 1 and notes.load_note(["Chemistry", "Latent Heat"], root)

        after["verified"] = True
        notes.save_note(path, after, root)
        extra = make_record([{"kind": "attribute", "text": "joule", "sentence_ids": ["c2"]}])
        extra_items = [make_item("c2", "joule", "Latent Heat")]
        assert component_placer.place([extra], extra_items, root=root, subject="Physics")["unchanged"] == 1
        assert notes.load_note(path, root) == after

        try:
            notes.save_note(["Physics", "Nobody", "Child"], dict(after, name="Child"), root)
            raise AssertionError("invalid parent accepted")
        except ValueError:
            pass

        out = relationship_store.save_components([record], items, root=root, subject="Physics")
        assert out["saved"] == 0 and out["skipped"] == 0, out

        print("AI18 COMPONENTIALISATION TESTS PASSED")


if __name__ == "__main__":
    main()
