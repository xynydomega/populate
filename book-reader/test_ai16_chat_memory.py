"""AI16: chat JSON is the only store; whole history, notes and saved books are searchable."""

import json
import tempfile
from pathlib import Path
from unittest.mock import patch

from fastapi.testclient import TestClient

import chats
import db
import harness
import migrate_ai16
import notes
from app import app


def main():
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        root = Path(tmp)
        with patch.object(chats, "CHATS_DIR", root / "chats"), patch.object(notes, "NOTES_DIR", root / "notes"), \
                patch.object(db, "DB_PATH", root / "books.db"):
            run(root)
    print("AI16 CHAT MEMORY TESTS PASSED")


def run(root):
    prompts = []

    def ask(message, session):
        harness.answer(message, qwen=lambda p: prompts.append(p) or "Maybe calorimetry measures warmth.",
                       session_id=session)
        return prompts[-1]

    cid = chats.save_turn(None, "My dog is called Biscuit", "Nice name.")
    for i in range(25):
        chats.save_turn(cid, f"filler number {i}", "Zebra explanation." if i == 0 else "ok")
    saved = chats.load(cid)["messages"]
    assert saved[-1]["turn_number"] == 26 and saved[-1]["session_id"] == cid and saved[-1]["created_at"]
    assert len(chats.context(chats.load(cid), "next")) == 13

    assert "[you said: this chat, turn 1]" in ask("What was my first question in this chat?", cid)
    assert "Biscuit" in ask("remind me about my dog", cid)  # 20+ turns back
    assert "filler number 24" in ask("explain that again", cid)
    hello = ask("hello there", cid)
    assert "not found" not in hello and "<search results>" not in hello
    assert "Zebra explanation" not in ask("tell me about zebra", cid)
    assert "Qwen said, not verified" in ask("you said something on zebra earlier", cid)
    assert "not found" in ask("what did I say about volcanoes?", cid)
    other = chats.save_turn(None, "unrelated start", "ok")
    assert f"chat {cid[:8]}, turn 1" in ask("did I mention Biscuit?", other)

    db.init_db()
    db.save_book({"id": "b", "title": "Physics", "format": "txt", "uploaded": 1.0,
                  "chapters": [{"text": "Calorimetry is the measurement of heat."}]})
    assert "[source: book 'Physics']" in ask("define calorimetry and heat", other)

    # Migration: missing records added once, logs archived, second run changes nothing
    log = root / "notes" / "conversations" / cid
    log.mkdir(parents=True)
    records = [{"turn_number": 1, "role": role, "content": text, "created_at": "2026-12-01T10:00:00+01:00"}
               for role, text in (("user", "old question"), ("assistant", "old answer"))]
    (log / "turns.jsonl").write_text("\n".join(json.dumps(r) for r in records), encoding="utf-8")
    before = len(chats.load(cid)["messages"])
    assert migrate_ai16.migrate() == 1
    after = chats.load(cid)["messages"]
    assert len(after) == before + 2 and after[0]["content"] == "old question" and not log.exists()
    assert migrate_ai16.migrate() == 0 and len(chats.load(cid)["messages"]) == len(after)

    client = TestClient(app)
    with patch("cleanup.available", return_value=True), patch("cleanup.converse", return_value="hi"):
        assert client.post("/api/map/chat", json={"message": "from the map"}).status_code == 200
    assert chats.load(chats.chat_id_for("map-session"))["messages"][0]["content"] == "from the map"
    assert chats.latest()["id"] in (cid, other)


if __name__ == "__main__":
    main()
