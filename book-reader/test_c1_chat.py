"""Qwen Chat C1: saved conversations, last 6 messages, errors."""

import tempfile
from pathlib import Path
from unittest.mock import patch

from fastapi.testclient import TestClient

import chats
import harness
from app import app

client = TestClient(app)


def main():
    seen = []

    def fake_answer(message, **kwargs):
        seen.append(message)
        return harness.MemoryAnswer(reply=f"reply {len(seen)}", notes_used=[], unknown=False, process_steps=[])

    with tempfile.TemporaryDirectory() as tmp, \
            patch.object(chats, "CHATS_DIR", Path(tmp)), \
            patch("harness.answer", fake_answer), \
            patch("cleanup.available", return_value=True):
        assert client.get("/api/chat/latest").json() == {"chat": None}
        assert client.post("/api/chat", json={"message": "  "}).status_code == 400
        assert client.post("/api/chat", json={"message": "x", "chat_id": "../x"}).status_code == 400
        chat_id = None
        for i in range(5):
            r = client.post("/api/chat", json={"message": f"q{i}", "chat_id": chat_id})
            assert r.status_code == 200
            chat_id = r.json()["chat_id"]
        assert seen[-1] == "q4"
        saved = client.get("/api/chat/latest").json()["chat"]
        assert saved["id"] == chat_id and len(saved["messages"]) == 10

        with patch("cleanup.available", return_value=False):
            r = client.post("/api/chat", json={"message": "hi", "chat_id": chat_id})
            assert r.status_code == 503 and "Groq" in r.json()["detail"]
            assert len(chats.load(chat_id)["messages"]) == 10

    assert "<title>Qwen Chat</title>" in client.get("/chat").text
    assert 'href="/chat"' in client.get("/").text
    print("C1 CHAT TESTS PASSED")


if __name__ == "__main__":
    main()
