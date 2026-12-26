"""Qwen Chat C2: list, reopen, rename, delete; menus."""

import tempfile
from pathlib import Path
from unittest.mock import patch

from fastapi.testclient import TestClient

import chats
from app import app

client = TestClient(app)


def main():
    with tempfile.TemporaryDirectory() as tmp, patch.object(chats, "CHATS_DIR", Path(tmp)):
        first = chats.save_turn(None, "first question", "a")
        second = chats.save_turn(None, "second question", "b")
        listed = client.get("/api/chats").json()["chats"]
        assert {c["id"] for c in listed} == {first, second}
        order = [c["id"] for c in listed]
        assert client.get(f"/api/chat/{first}").json()["chat"]["messages"][0]["content"] == "first question"
        assert client.patch(f"/api/chat/{first}", json={"title": "Matter"}).status_code == 200
        listed = client.get("/api/chats").json()["chats"]
        assert [c["id"] for c in listed] == order
        assert {c["title"] for c in listed} == {"Matter", "second question"}
        assert client.patch(f"/api/chat/{first}", json={"title": " "}).status_code == 400
        assert client.delete(f"/api/chat/{first}").status_code == 200
        assert client.get(f"/api/chat/{first}").status_code == 404
        assert client.get("/api/chat/nonsense").status_code == 400
        assert [c["id"] for c in client.get("/api/chats").json()["chats"]] == [second]

    page = client.get("/chat").text
    assert 'id="menuBtn"' in page and 'id="historyBtn"' in page and 'id="sidebar"' in page
    assert 'id="history"' in page
    menu_end = page.index("</nav>")
    assert page.index('id="history"') > menu_end
    assert "AI assistant chat" not in page
    assert 'href="/chat" target="_blank" data-testid="menu-ai-chat"' in client.get("/map").text
    print("C2 HISTORY TESTS PASSED")


if __name__ == "__main__":
    main()