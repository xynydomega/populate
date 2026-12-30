"""AI20 phase 1: build_stack retrieves notes + anchors into a working stack."""

import tempfile
from pathlib import Path

import notes
import stack_engine


def _note(name, definition, purpose="", attributes=None, relationships=None, verified=False):
    return {
        "name": name,
        "definition": definition,
        "purpose": purpose,
        "attributes": attributes or [],
        "relationships": relationships or [],
        "verified": verified,
        "date": "2026-12-27",
        "source": "test",
    }


def main():
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp) / "notes"
        notes.save_note(
            ["Physics", "Heat Capacity"],
            _note(
                "Heat Capacity",
                "Heat needed to raise temperature by one kelvin.",
                purpose="Describe thermal storage.",
                attributes=[{"name": "SI unit", "behaviours": ["Measured in J/K."]}],
                relationships=["related to temperature"],
            ),
            root,
        )
        notes.save_note(
            ["Physics", "Temperature"],
            _note("Temperature", "Average kinetic energy of particles."),
            root,
        )
        notes.save_note(
            ["Maths", "Statistics"],
            _note("Statistics", "Collects and analyses data."),
            root,
        )

        # all notes
        stack = stack_engine.build_stack(root=root)
        assert stack["meta"]["notes_loaded"] == 3
        assert stack["meta"]["anchors_loaded"] == 0
        assert len(stack["entries"]) == 3
        assert stack["query"] == {"subject": None, "concept": None}
        assert stack["revisions"][0]["change"] == "created"
        assert stack["contradictions"] == []
        paths = {e["note_path"] for e in stack["entries"]}
        assert paths == {
            "physics/heat-capacity",
            "physics/temperature",
            "maths/statistics",
        }

        # subject filter
        phys = stack_engine.build_stack(root=root, subject="physics")
        assert phys["meta"]["notes_loaded"] == 2
        assert all(e["concept_path"][0].casefold() == "physics" for e in phys["entries"])

        # concept filter (any segment after subject)
        hc = stack_engine.build_stack(root=root, subject="Physics", concept="heat capacity")
        assert hc["meta"]["notes_loaded"] == 1
        entry = hc["entries"][0]
        assert entry["definition"].startswith("Heat needed")
        assert entry["purpose"] == "Describe thermal storage."
        assert entry["attributes"][0]["name"] == "SI unit"
        assert "Measured in J/K." in entry["behaviours"]
        assert entry["relationships"] == ["related to temperature"]
        assert entry["verified"] is False

        # relationships aggregated from notes
        assert any(r["from"] == "physics/heat-capacity" for r in hc["relationships"])

        # unknown subject -> empty stack, still valid shape
        empty = stack_engine.build_stack(root=root, subject="Chemistry")
        assert empty["meta"]["notes_loaded"] == 0
        assert empty["entries"] == []

        # anchors attached when present
        import anchors as anchors_mod
        anchors_mod.record_anchors(
            ["Physics", "Heat Capacity"],
            [{
                "kind": "definition",
                "text": "Heat needed to raise temperature by one kelvin.",
                "occurrences": [{"id": "s1", "page": 51}],
            }],
            {"s1": {"text": "Heat needed to raise temperature by one kelvin.", "book": "Physics", "page": 51}},
            root,
        )
        with_anch = stack_engine.build_stack(root=root, subject="Physics", concept="heat capacity")
        assert with_anch["meta"]["anchors_loaded"] == 1
        assert with_anch["entries"][0]["anchors"][0]["fragment"]["sentence_id"] == "s1"

        # pure read: note file unchanged after build
        before = (root / "physics" / "heat-capacity" / "concept.json").read_bytes()
        stack_engine.build_stack(root=root)
        after = (root / "physics" / "heat-capacity" / "concept.json").read_bytes()
        assert before == after, "build_stack must not rewrite notes"

        # ---- AI20.2-4 merge + anchors + relationships (fresh root) ----
        mroot = Path(tempfile.mkdtemp()) / "notes"
        notes.save_note(
            ["Physics", "Heat Capacity"],
            _note(
                "Heat Capacity",
                "Heat needed to raise temperature by one kelvin.",
                purpose="Describe thermal storage.",
                attributes=[{"name": "SI unit", "behaviours": ["Measured in J/K."]}],
                relationships=["related to temperature"],
            ),
            mroot,
        )
        stack = stack_engine.build_stack(root=mroot, subject="Physics", concept="heat capacity")
        entry0 = stack["entries"][0]
        assert entry0["definition"] == "Heat needed to raise temperature by one kelvin."
        assert entry0["attributes"][0]["name"] == "SI unit"
        assert "Measured in J/K." in entry0["behaviours"]
        assert entry0["relationships"] == ["related to temperature"]
        assert entry0["anchors"] == []

        # merge adds new attribute + behaviour, keeps old
        r = stack_engine.merge_entry(stack, {
            "concept_path": ["Physics", "Heat Capacity"],
            "attributes": [{"name": "Symbol", "behaviours": ["Uses capital C."]}],
            "behaviours": ["Applies to solids and liquids."],
            "relationships": ["part of thermodynamics"],
            "anchors": [{"anchor_id": "a1", "fragment": {"text": "specific heat"}}],
        })
        assert r["action"] == "merged"
        names = {a["name"] for a in entry0["attributes"]}
        assert names == {"SI unit", "Symbol"}, names
        assert entry0["behaviours"] == ["Measured in J/K.", "Applies to solids and liquids."], entry0["behaviours"]
        assert "part of thermodynamics" in entry0["relationships"], entry0["relationships"]
        assert entry0["anchors"][0]["anchor_id"] == "a1"

        # second merge does not duplicate attribute/behaviour/anchor/relationship
        stack_engine.merge_entry(stack, {
            "concept_path": ["Physics", "Heat Capacity"],
            "attributes": [{"name": "SI unit", "behaviours": ["Measured in J/K."]}],
            "behaviours": ["Measured in J/K."],
            "relationships": ["part of thermodynamics"],
            "anchors": [{"anchor_id": "a1", "fragment": {"text": "specific heat"}}],
        })
        names = {a["name"] for a in entry0["attributes"]}
        assert names == {"SI unit", "Symbol"}, names
        assert entry0["behaviours"] == ["Measured in J/K.", "Applies to solids and liquids."]
        assert entry0["relationships"].count("part of thermodynamics") == 1, entry0["relationships"]
        assert [a["anchor_id"] for a in entry0["anchors"]] == ["a1"]

        # merge a NEW concept path adds a new entry
        before_count = len(stack["entries"])
        stack_engine.merge_entry(stack, {
            "concept_path": ["Physics", "Temperature"],
            "definition": "Average kinetic energy.",
            "relationships": ["related to heat"],
        })
        assert len(stack["entries"]) == before_count + 1
        temp_entry = [e for e in stack["entries"] if e["note_path"] == "physics/temperature"][0]
        assert temp_entry["definition"] == "Average kinetic energy."

        # anchors unioned across contributions for same path
        stack_engine.merge_entry(stack, {
            "concept_path": ["Physics", "Heat Capacity"],
            "anchors": [{"anchor_id": "a2", "fragment": {"text": "latent heat"}}],
        })
        assert [a["anchor_id"] for a in entry0["anchors"]] == ["a1", "a2"]

        print("AI20 STACK ENGINE TESTS PASSED")


if __name__ == "__main__":
    main()

# ============================================================
# AI20 PHASE 3 TESTS
# ============================================================

def _ai20_p3_tests():
    import copy
    import json
    import tempfile
    from pathlib import Path

    from stack_engine import detect_contradictions, record_revision

    def entry(
        definition="",
        behaviours=None,
        attributes=None,
        path=None,
    ):
        return {
            "concept_path": path or ["Physics", "Force"],
            "note_path": "physics/force",
            "definition": definition,
            "attributes": attributes or [],
            "behaviours": behaviours or [],
            "purpose": "",
            "relationships": [],
            "anchors": [],
            "verified": False,
        }

    def stack(entries=None):
        return {
            "stack_id": "test-ai20-phase3",
            "built_at": "2026-12-28T00:00:00+00:00",
            "query": {"subject": "Physics", "concept": "Force"},
            "entries": entries or [],
            "relationships": [],
            "contradictions": [],
            "revisions": [{
                "rev": 1,
                "at": "2026-12-28T00:00:00+00:00",
                "change": "created",
            }],
            "meta": {
                "notes_loaded": len(entries or []),
                "anchors_loaded": 0,
            },
        }

    # 1. Empty stack
    s = stack()
    assert detect_contradictions(s) == []

    # 2. Identical normalized definitions
    s = stack([
        entry("Force causes acceleration"),
        entry("  force CAUSES acceleration  "),
    ])

    assert detect_contradictions(s) == []

    # 3. Conflicting definitions
    s = stack([
        entry("Force causes acceleration"),
        entry("Force prevents acceleration"),
    ])

    result = detect_contradictions(s)

    assert len(result) == 1
    assert result[0]["kind"] == "definition"

    # 4. Repeated detection remains idempotent
    original = copy.deepcopy(result)

    assert detect_contradictions(s) == original
    assert len(s["contradictions"]) == 1

    # 5. Different concept paths do not conflict
    s = stack([
        entry("Force causes acceleration"),
        entry(
            "Force prevents acceleration",
            path=["Physics", "Energy"],
        ),
    ])

    assert detect_contradictions(s) == []

    # 6. Explicitly opposite behaviours
    s = stack([
        entry(
            behaviours=["moves objects", "does not moves objects"],
        ),
    ])

    result = detect_contradictions(s)

    assert len(result) == 1
    assert result[0]["kind"] == "behaviour"

    # 7. Different non-opposite behaviours coexist
    s = stack([
        entry(
            behaviours=["moves objects", "changes direction"],
        ),
    ])

    assert detect_contradictions(s) == []

    # 8. Attribute-specific contradiction
    s = stack([
        entry(
            attributes=[{
                "name": "motion",
                "behaviours": [
                    "causes movement",
                    "does not causes movement",
                ],
            }],
        ),
    ])

    result = detect_contradictions(s)

    assert len(result) == 1
    assert result[0]["attribute"] == "motion"

    # 9. Original text preserved
    s = stack([
        entry("  Original Definition  "),
        entry("Different Definition"),
    ])

    before = copy.deepcopy(s["entries"])

    detect_contradictions(s)

    assert s["entries"] == before
    assert s["contradictions"][0]["left"] == "  Original Definition  "

    # 10. Ordered revisions
    s = stack()

    r2 = record_revision(s, "merged contribution")
    r3 = record_revision(s, "detected contradiction")

    assert r2["rev"] == 2
    assert r3["rev"] == 3
    assert len(s["revisions"]) == 3
    assert r2["at"].endswith("+00:00")

    # 11. Consecutive duplicate revision is idempotent
    again = record_revision(s, "detected contradiction")

    assert again == r3
    assert len(s["revisions"]) == 3

    # 12. Same change after a different change is valid
    record_revision(s, "merged contribution")

    assert len(s["revisions"]) == 4
    assert s["revisions"][-1]["rev"] == 4

    # 13. Snapshot persistence
    with tempfile.TemporaryDirectory() as tmp:

        root = Path(tmp)
        s = stack()

        record_revision(s, "first snapshot", root=root)

        target = root / "_stacks" / "test-ai20-phase3.json"

        assert target.is_file()

        loaded = json.loads(target.read_text(encoding="utf-8"))

        assert loaded == s

        # Repeated request does not duplicate revision.
        record_revision(s, "first snapshot", root=root)

        loaded = json.loads(target.read_text(encoding="utf-8"))

        assert len(loaded["revisions"]) == 2

        # New revision updates the same snapshot.
        record_revision(s, "second snapshot", root=root)

        loaded = json.loads(target.read_text(encoding="utf-8"))

        assert loaded == s
        assert len(loaded["revisions"]) == 3

        # No temporary files remain.
        assert list((root / "_stacks").glob("*.tmp")) == []

    # 14. Invalid stack IDs rejected
    with tempfile.TemporaryDirectory() as tmp:

        s = stack()
        s["stack_id"] = "../concept"

        before = copy.deepcopy(s["revisions"])

        try:
            record_revision(s, "unsafe", root=tmp)
            assert False, "Unsafe stack_id accepted"
        except ValueError:
            pass

        assert s["revisions"] == before

    # 15. Invalid change rejected
    s = stack()

    try:
        record_revision(s, "")
        assert False, "Empty revision accepted"
    except ValueError:
        pass

    # 16. No persistence without explicit root
    s = stack()

    record_revision(s, "memory only")

    assert len(s["revisions"]) == 2

    # 17. JSON serialization
    json.dumps(s, ensure_ascii=False)

    # 18. Original entries survive revisions
    s = stack([
        entry(
            "Original",
            behaviours=["moves objects"],
            attributes=[{
                "name": "motion",
                "behaviours": ["changes position"],
            }],
        ),
    ])

    before = copy.deepcopy(s["entries"])

    record_revision(s, "verified contribution")

    assert s["entries"] == before

    print("AI20 Phase 3: all 18 tests passed.")


_ai20_p3_tests()
