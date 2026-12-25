"""Saved Qwen conversations (C1): one JSON file per chat in data/chats/."""

import json
import os
import re
import uuid
from datetime import datetime
from pathlib import Path

CHATS_DIR = Path(__file__).parent / "data" / "chats"
HISTORY = 6  # messages sent to the model, newest included


def _file(chat_id: str) -> Path:
    if not re.fullmatch(r"[0-9a-f]{32}", chat_id):
        raise ValueError("Bad chat id")
    return CHATS_DIR / f"{chat_id}.json"


def load(chat_id: str) -> dict | None:
    f = _file(chat_id)
    return json.loads(f.read_text(encoding="utf-8")) if f.exists() else None


def latest() -> dict | None:
    files = sorted(CHATS_DIR.glob("*.json"), key=lambda f: f.stat().st_mtime_ns, reverse=True)
    return json.loads(files[0].read_text(encoding="utf-8")) if files else None


def context(chat: dict | None, message: str) -> list[dict]:
    past = chat["messages"] if chat else []
    recent = (past + [{"role": "user", "content": message}])[-HISTORY:]
    return [{"role": m["role"], "content": m["content"]} for m in recent]


def save_turn(chat_id: str | None, message: str, reply: str) -> str:
    chat = (load(chat_id) if chat_id else None) or {"id": uuid.uuid4().hex, "messages": []}
    now = datetime.now().isoformat(timespec="seconds")
    chat["messages"] += [
        {"role": "user", "content": message, "at": now},
        {"role": "assistant", "content": reply, "at": now},
    ]
    CHATS_DIR.mkdir(parents=True, exist_ok=True)
    target = _file(chat["id"])
    tmp = target.with_suffix(".tmp")
    tmp.write_text(json.dumps(chat, indent=2, ensure_ascii=False), encoding="utf-8")
    tmp.replace(target)
    return chat["id"]


def _title(chat: dict) -> str:
    first = chat["messages"][0]["content"] if chat["messages"] else "New chat"
    return chat.get("title") or " ".join(first.split())[:40]


def list_chats() -> list[dict]:
    files = sorted(CHATS_DIR.glob("*.json"), key=lambda f: f.stat().st_mtime_ns, reverse=True)
    found = (json.loads(f.read_text(encoding="utf-8")) for f in files)
    return [{"id": c["id"], "title": _title(c)} for c in found]


def rename(chat_id: str, title: str) -> bool:
    chat = load(chat_id)
    if not chat:
        return False
    target = _file(chat_id)
    stamp = target.stat()
    chat["title"] = title
    target.write_text(json.dumps(chat, indent=2, ensure_ascii=False), encoding="utf-8")
    os.utime(target, ns=(stamp.st_atime_ns, stamp.st_mtime_ns))  # renaming keeps the order
    return True


def delete(chat_id: str) -> bool:
    target = _file(chat_id)
    if not target.exists():
        return False
    target.unlink()
    return True
