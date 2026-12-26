"""Mental Map M1–M4: page, links, zoom/clouds, shell, manual nodes."""

from fastapi.testclient import TestClient

from app import app

client = TestClient(app)  # no context manager: skips startup (no voice download)


def test_map_page_loads():
    r = client.get("/map")
    assert r.status_code == 200
    assert "<title>Mental Map</title>" in r.text


def test_reader_links_to_map():
    assert 'href="/map"' in client.get("/").text


def test_map_links_back():
    html = client.get("/map").text
    assert 'data-testid="menu-book-reader"' in html
    assert 'href="/"' in html


def test_m2_map_area_present():
    html = client.get("/map").text
    assert 'id="mapArea"' in html
    assert 'id="mapWorld"' in html


def test_m2_pan_and_zoom_handlers():
    html = client.get("/map").text
    assert "pointerdown" in html
    assert "pointermove" in html
    assert "wheel" in html
    assert "pointers.size === 2" in html
    assert 'id="zoomIn"' in html
    assert 'id="zoomOut"' in html


def test_m2_clouds_present():
    html = client.get("/map").text
    assert "spawnClouds" in html
    assert "cloud" in html


def test_m3_hamburger_menu():
    html = client.get("/map").text
    assert 'data-testid="menu-btn"' in html
    assert 'data-testid="menu-dropdown"' in html
    for item in ("menu-book-reader", "menu-topics", "menu-recent-topics",
                 "menu-ai-chat", "menu-activities", "menu-tracker"):
        assert f'data-testid="{item}"' in html, f"missing {item}"


def test_m3_search_bar():
    html = client.get("/map").text
    assert 'data-testid="search-input"' in html
    assert 'id="searchBar"' in html


def test_m3_chat_input_pill():
    html = client.get("/map").text
    assert 'data-testid="chat-pill"' in html
    assert 'data-testid="chat-input"' in html
    assert 'data-testid="chat-send"' in html


def test_m3_chat_reply_box():
    html = client.get("/map").text
    assert 'id="chatReply"' in html
    assert 'id="chatReplyScroll"' in html
    assert 'data-testid="chat-reply"' in html


def test_m3_map_empty_no_sample_content():
    html = client.get("/map").text
    assert "PHY 101" not in html
    assert "Authority" not in html
    assert "jurisdiction" not in html


def test_m4_create_panel():
    html = client.get("/map").text
    assert 'data-testid="create-panel"' in html
    assert 'data-testid="node-name"' in html
    assert 'data-testid="type-topic"' in html
    assert 'data-testid="type-concept"' in html
    assert 'data-testid="type-detail"' in html
    assert 'data-testid="confirm-create"' in html


def test_m4_node_types_and_sizes():
    html = client.get("/map").text
    assert ".node.topic" in html
    assert ".node.concept" in html
    assert ".node.detail" in html
    assert "120px" in html  # topic diameter
    assert "80px" in html   # concept diameter
    assert "50px" in html   # detail diameter


def test_m4_drag_and_persistence():
    html = client.get("/map").text
    assert "mentalMapNodes" in html
    assert "localStorage" in html
    assert "nodeDrag" in html


def test_m4_edit_and_delete():
    html = client.get("/map").text
    assert 'data-testid="edit-panel"' in html
    assert 'data-testid="delete-node"' in html
    assert 'data-testid="save-node"' in html


def test_m4_organise_in_menu():
    html = client.get("/map").text
    assert 'data-testid="menu-organise"' in html


if __name__ == "__main__":
    test_map_page_loads()
    test_reader_links_to_map()
    test_map_links_back()
    test_m2_map_area_present()
    test_m2_pan_and_zoom_handlers()
    test_m2_clouds_present()
    test_m3_hamburger_menu()
    test_m3_search_bar()
    test_m3_chat_input_pill()
    test_m3_chat_reply_box()
    test_m3_map_empty_no_sample_content()
    test_m4_create_panel()
    test_m4_node_types_and_sizes()
    test_m4_drag_and_persistence()
    test_m4_edit_and_delete()
    test_m4_organise_in_menu()
    print("M1–M4 MAP TESTS PASSED")
