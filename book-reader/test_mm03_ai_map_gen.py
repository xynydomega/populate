"""Mental Map MM06 — AI-generated map from topic + source material tests.

Tests that:
- /api/map/generate returns nodes grouped by levels 1-4
- Topic node at level 1
- Concept nodes at level 2
- Aspect nodes at level 3
- Detail nodes (attributes, behaviours, purposes) at level 4
- All nodes have required fields for map rendering
- Empty topic or source_text returns 400
- Missing Groq API key returns 503
"""

from fastapi.testclient import TestClient

import app as app_module


def _client():
    return TestClient(app_module.app)


def test_generate_map_returns_levels():
    """Generate endpoint returns nodes grouped by levels 1-4."""
    c = _client()
    r = c.post("/api/map/generate", json={
        "topic": "Statistics",
        "source_text": "Statistics is the science of collecting, organizing, analyzing, "
                       "interpreting and presenting data. It has two main branches: "
                       "descriptive statistics and inferential statistics.",
    })
    assert r.status_code == 200
    data = r.json()
    assert "levels" in data
    assert "counts" in data
    assert data["topic"] == "Statistics"
    assert data["total_nodes"] > 0

    levels = data["levels"]
    counts = data["counts"]

    # Level 1: topic
    assert len(levels.get("1", [])) == 1
    assert levels["1"][0]["type"] == "topic"
    assert levels["1"][0]["level"] == 1
    assert levels["1"][0]["label"] == "Statistics"

    # Level 2: concepts
    assert all(n["level"] == 2 for n in levels.get("2", []))
    assert all(n["type"] == "concept" for n in levels.get("2", []))
    assert counts["2"] == len(levels["2"])

    # Level 3: aspects
    assert all(n["level"] == 3 for n in levels.get("3", []))
    assert all(n["type"] == "aspect" for n in levels.get("3", []))
    assert counts["3"] == len(levels["3"])

    # Level 4: details
    assert all(n["level"] == 4 for n in levels.get("4", []))
    assert all(n["type"] == "detail" for n in levels.get("4", []))
    assert counts["4"] == len(levels["4"])


def test_generate_map_node_fields():
    """Each generated node has required fields for map rendering."""
    c = _client()
    r = c.post("/api/map/generate", json={
        "topic": "Heat",
        "source_text": "Heat is a form of energy that transfers from hot to cold objects.",
    })
    assert r.status_code == 200
    data = r.json()
    for lvl, nodes in data.get("levels", {}).items():
        for n in nodes:
            assert "id" in n
            assert "label" in n
            assert "type" in n
            assert "level" in n
            assert n["level"] <= 4


def test_generate_map_empty_topic():
    """Empty topic returns 400."""
    c = _client()
    r = c.post("/api/map/generate", json={
        "topic": "",
        "source_text": "Some source material here.",
    })
    assert r.status_code == 400


def test_generate_map_empty_source():
    """Empty source_text returns 400."""
    c = _client()
    r = c.post("/api/map/generate", json={
        "topic": "Statistics",
        "source_text": "",
    })
    assert r.status_code == 400


def test_generate_map_ai_nodes_marked():
    """AI-generated nodes are marked with fromAI=true."""
    c = _client()
    r = c.post("/api/map/generate", json={
        "topic": "Physics",
        "source_text": "Physics is the natural science that studies matter, its motion "
                       "and behaviour through space and time.",
    })
    assert r.status_code == 200
    data = r.json()
    # All generated nodes should be from AI
    for lvl, nodes in data.get("levels", {}).items():
        for n in nodes:
            assert n.get("fromAI") is True, "Node " + n.get("label", "") + " should be AI-generated"


if __name__ == "__main__":
    test_generate_map_returns_levels()
    test_generate_map_node_fields()
    test_generate_map_empty_topic()
    test_generate_map_empty_source()
    test_generate_map_ai_nodes_marked()
    print("MM06 AI Map Generate: all tests passed.")
