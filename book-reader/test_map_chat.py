"""P2 map chat: /api/map/chat endpoint, guards, reply box markup."""

import sys
from unittest import mock

import cleanup
import harness
from fastapi.testclient import TestClient

from app import app

client = TestClient(app)  # no context manager: skips startup (no voice download)


def test_chat_endpoint_ok():
    with mock.patch.object(harness, "answer", return_value=harness.MemoryAnswer(
        reply="Hello from the map.", notes_used=[], unknown=False, process_steps=[]
    )), \
         mock.patch.object(cleanup, "available", return_value=True):
        r = client.post("/api/map/chat", json={"message": "hi"})
    assert r.status_code == 200, (r.status_code, r.text[:200])
    assert r.json()["reply"] == "Hello from the map."
    assert r.json()["unknown"] is False


def test_chat_empty_message():
    r = client.post("/api/map/chat", json={"message": "   "})
    assert r.status_code == 400, (r.status_code, r.text[:200])
    assert r.json()["detail"] == "Say something first"


def test_chat_model_down():
    with mock.patch.object(cleanup, "available", return_value=False):
        r = client.post("/api/map/chat", json={"message": "hi"})
    assert r.status_code == 503, (r.status_code, r.text[:200])
    assert "Groq" in r.json()["detail"]


def test_map_page_has_reply_box():
    r = client.get("/map")
    assert r.status_code == 200
    html = r.text
    assert 'id="chatReply"' in html
    assert 'id="chatReplyScroll"' in html
    assert 'data-testid="chat-reply"' in html
    assert "rSent" in html
    assert "/api/map/chat" in html


if __name__ == "__main__":
    test_chat_endpoint_ok()
    test_chat_empty_message()
    test_chat_model_down()
    test_map_page_has_reply_box()
    print("test_map_chat: OK")
    sys.exit(0)
