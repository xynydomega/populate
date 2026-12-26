"""AI16 one-off: copy turns.jsonl records into chat JSON, verify, then archive the logs.

Run from book-reader: python migrate_ai16.py
Nothing is written or moved unless every log record is present in the result. Safe to run twice.
"""

import json
import os
import shutil
import uuid
from collections import Counter

import chats
import notes


def _pairs(messages):
    out = []
    for m in messages:
        if m["role"] == "user" or not out:
            out.append([m])
        else:
            out[-1].append(m)
    return out


def _key(pair):
    return tuple((m["role"], m["content"]) for m in pair)


def merge(chat: dict, records: list[dict]) -> dict:
    existing = _pairs([dict(m) for m in chat["messages"]])
    spare = Counter(_key(p) for p in existing)
    logged = {}
    for r in records:
        logged.setdefault(r.get("turn_number"), []).append(r)
    for turn in logged.values():
        pair = [{"role": r["role"], "content": r["content"], "at": str(r.get("created_at", ""))[:19],
                 "created_at": r.get("created_at", "")} for r in turn]
        if spare[_key(pair)]:
            spare[_key(pair)] -= 1
        else:
            existing.append(pair)
    existing.sort(key=lambda p: str(p[0].get("at", ""))[:19])
    messages = []
    for number, pair in enumerate(existing, 1):
        for m in pair:
            m.setdefault("at", "")
            m.setdefault("created_at", m["at"])
            m.update(session_id=chat["id"], turn_number=number)
            messages.append(m)
    return {**chat, "messages": messages}


def migrate(root=None) -> int:
    base = (root or notes.NOTES_DIR) / "conversations"
    logs = [f for f in base.glob("*/turns.jsonl") if f.parent.name != "archive"]
    records = {}
    for f in logs:
        lines = f.read_text(encoding="utf-8").splitlines()
        records.setdefault(chats.chat_id_for(f.parent.name), []).extend(json.loads(x) for x in lines if x.strip())
    ids = set(records) | {f.stem for f in chats.CHATS_DIR.glob("*.json")}
    results = []
    for chat_id in ids:
        chat = chats.load(chat_id) or {"id": chat_id, "messages": []}
        new = merge(chat, records.get(chat_id, []))
        have = Counter((m["role"], m["content"]) for m in new["messages"])
        need = Counter((r["role"], r["content"]) for r in records.get(chat_id, []))
        if need - have or len(new["messages"]) < len(chat["messages"]):
            raise RuntimeError(f"Check failed for chat {chat_id}; nothing was changed")
        results.append(new)
    for chat in results:
        target = chats.CHATS_DIR / f"{chat['id']}.json"
        stamp = target.stat() if target.exists() else None
        chats.write(chat)
        if stamp:  # keep the chat list order
            os.utime(target, ns=(stamp.st_atime_ns, stamp.st_mtime_ns))
    for f in logs:
        target = base / "archive" / f"{f.parent.name}-{uuid.uuid4().hex[:6]}"
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.move(str(f.parent), str(target))
    return len(logs)


if __name__ == "__main__":
    print(f"Migrated and archived {migrate()} log(s); all records verified.")
