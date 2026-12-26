"""Saved Qwen conversations (C1): one JSON file per chat in data/chats/."""

import hashlib
import json
import os
import re
import uuid
from datetime import datetime
from pathlib import Path

CHATS_DIR = Path(__file__).parent / "data" / "chats"
HISTORY_TURNS = 6  # turns always sent to the model
_COMMON = set("a an and are about be but can could did do does for from had has have how i in is it its me my of on or our please said say so tell that the their them then there they this to us was we were what when where which who why will with would you your again explain earlier previous remind first last question".split())


def _file(chat_id: str) -> Path:
    if not re.fullmatch(r"[0-9a-f]{32}", chat_id):
        raise ValueError("Bad chat id")
    return CHATS_DIR / f"{chat_id}.json"


def load(chat_id: str) -> dict | None:
    f = _file(chat_id)
    return json.loads(f.read_text(encoding="utf-8")) if f.exists() else None


def latest() -> dict | None:
    files = sorted(CHATS_DIR.glob("*.json"), key=lambda f: f.stat().st_mtime_ns, reverse=True)
    for f in files:
        chat = json.loads(f.read_text(encoding="utf-8"))
        if chat.get("source") != "map":
            return chat
    return None


def chat_id_for(session_id: str) -> str:
    """Chat id for any session id (map chat uses names such as 'map-session')."""
    if re.fullmatch(r"[0-9a-f]{32}", session_id):
        return session_id
    return hashlib.md5(session_id.encode("utf-8")).hexdigest()


def context(chat: dict | None, message: str) -> list[dict]:
    past = chat["messages"] if chat else []
    recent = past[-HISTORY_TURNS * 2:] + [{"role": "user", "content": message}]
    return [{"role": m["role"], "content": m["content"]} for m in recent]


def save_turn(chat_id: str | None, message: str, reply: str, **extra) -> str:
    chat = (load(chat_id) if chat_id else None) or {"id": chat_id or uuid.uuid4().hex, "messages": [], **extra}
    now = datetime.now().isoformat(timespec="seconds")
    number = max((m.get("turn_number", 0) for m in chat["messages"]), default=len(chat["messages"]) // 2) + 1
    for role, content in (("user", message), ("assistant", reply)):
        chat["messages"].append({"role": role, "content": content, "at": now, "created_at": now,
                                 "session_id": chat["id"], "turn_number": number})
    write(chat)
    return chat["id"]


def write(chat: dict) -> None:
    CHATS_DIR.mkdir(parents=True, exist_ok=True)
    target = _file(chat["id"])
    tmp = target.with_suffix(".tmp")
    tmp.write_text(json.dumps(chat, indent=2, ensure_ascii=False), encoding="utf-8")
    tmp.replace(target)


def words(text: str) -> set[str]:
    return set(re.findall(r"\w+", text.casefold())) - _COMMON


def search(wanted: set[str], current: str | None, include_qwen: bool, limit: int = 8) -> list[dict]:
    """Whole-word matches over every chat; this chat first. Recent turns are skipped (already in the prompt)."""
    found = []
    for file in CHATS_DIR.glob("*.json"):
        chat = json.loads(file.read_text(encoding="utf-8"))
        here = chat["id"] == current
        messages = chat["messages"][:-HISTORY_TURNS * 2] if here else chat["messages"]
        for m in messages:
            if m["role"] != "user" and not include_qwen:
                continue
            score = len(wanted & words(m["content"]))
            if score:
                found.append((not here, -score, m.get("turn_number", 0),
                              {"chat": chat["id"], "here": here, "turn": m.get("turn_number"),
                               "role": m["role"], "content": m["content"]}))
    found.sort(key=lambda f: f[:3])
    return [f[3] for f in found[:limit]]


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
