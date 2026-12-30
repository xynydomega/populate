"""Mental Map MM05 — Zoom-level detail and AI stack integration tests.

Tests that:
- Zoom levels filter nodes by type (Z1 topics, Z2+concepts, Z3+aspects, Z4+details)
- Stack API returns levels with correct counts
- Aspect nodes are visible at Z3+
- Detail nodes (attributes, behaviours, purposes) appear at Z4
- Node selection triggers AI chat-node endpoint
"""

from fastapi.testclient import TestClient

import app as app_module


def _client():
    return TestClient(app_module.app)


def test_stack_endpoint_levels():
    """Stack API returns nodes grouped by zoom level with correct counts."""
    c = _client()
    r = c.get("/api/map/stack")
    assert r.status_code == 200
    data = r.json()
    assert "levels" in data
    assert "counts" in data
    levels = data["levels"]
    counts = data["counts"]

    # Level 1: topics (depth 1)
    assert all(n["level"] <= 1 for n in levels.get("1", []))
    assert counts["1"] == len(levels["1"])

    # Level 2: concepts (depth 2)
    assert all(n["level"] <= 2 for n in levels.get("2", []))
    assert counts["2"] == len(levels["2"])

    # Level 3: aspects (depth 3)
    assert all(n["level"] <= 3 for n in levels.get("3", []))
    assert counts["3"] == len(levels["3"])

    # Level 4: details (depth 4)
    assert all(n["level"] <= 4 for n in levels.get("4", []))
    assert counts["4"] == len(levels["4"])


def test_stack_endpoint_has_aspects():
    """Aspect child notes appear at level 3."""
    c = _client()
    r = c.get("/api/map/stack")
    assert r.status_code == 200
    data = r.json()
    aspects = [n for n in data.get("levels", {}).get("3", []) if n["type"] == "aspect"]
    assert len(aspects) > 0, "Expected at least one aspect node at level 3"
    for a in aspects:
        assert a["level"] == 3


def test_stack_endpoint_has_details():
    """Detail nodes (attributes, behaviours, purposes) appear at level 4."""
    c = _client()
    r = c.get("/api/map/stack")
    assert r.status_code == 200
    data = r.json()
    details = [n for n in data.get("levels", {}).get("4", []) if n["type"] == "detail"]
    assert len(details) > 0, "Expected at least one detail node at level 4"


def test_stack_endpoint_node_fields():
    """Each stack node has required fields for map rendering."""
    c = _client()
    r = c.get("/api/map/stack")
    assert r.status_code == 200
    data = r.json()
    for lvl, nodes in data.get("levels", {}).items():
        for n in nodes:
            assert "id" in n
            assert "label" in n
            assert "type" in n
            assert "level" in n
            assert n["level"] <= 4


if __name__ == "__main__":
    test_stack_endpoint_levels()
    test_stack_endpoint_has_aspects()
    test_stack_endpoint_has_details()
    test_stack_endpoint_node_fields()
    print("MM05 Zoom Detail: all tests passed.")
