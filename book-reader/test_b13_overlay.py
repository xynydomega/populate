"""P3 B13: map opens as an overlay inside the reader; close-map wiring."""

import sys

from fastapi.testclient import TestClient

from app import app

client = TestClient(app)  # no context manager: skips startup (no voice download)


def test_reader_has_overlay_wiring():
    r = client.get("/")
    assert r.status_code == 200
    html = r.text
    assert "mapOverlay" in html
    assert "mapFrame" in html
    assert '"close-map"' in html


def test_map_can_close_overlay():
    r = client.get("/map")
    assert r.status_code == 200
    html = r.text
    assert '"close-map"' in html
    assert "window.top" in html


def test_map_link_keeps_href():
    assert 'href="/map"' in client.get("/").text


if __name__ == "__main__":
    test_reader_has_overlay_wiring()
    test_map_can_close_overlay()
    test_map_link_keeps_href()
    print("test_b13_overlay: OK")
    sys.exit(0)
