"""Single SQLite database for everything (B8).

Tables:
  books     - id, title, format, uploaded, pages, data (full book JSON)
  progress  - per-book resume position (FK cascade)
  settings  - one row 'prefs' holding the settings JSON
  marks     - bookmarks + highlights (B11)

Legacy JSON files (books/*/book.json, progress.json, .preferences.json)
are migrated into the DB on startup; original uploaded files
(books/*/original.*) stay on disk so OCR can re-parse them later.
"""

import json
import re
import sqlite3
import time
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent / "books.db"

_SCHEMA = """
CREATE TABLE IF NOT EXISTS books (
    id       TEXT PRIMARY KEY,
    title    TEXT NOT NULL,
    format   TEXT NOT NULL,
    uploaded REAL NOT NULL,
    pages    INTEGER,
    data     TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS progress (
    book_id   TEXT PRIMARY KEY REFERENCES books(id) ON DELETE CASCADE,
    chapter   INTEGER NOT NULL,
    sentence  INTEGER NOT NULL,
    updated   REAL NOT NULL
);
CREATE TABLE IF NOT EXISTS settings (
    key   TEXT PRIMARY KEY,
    value TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS marks (
    id       INTEGER PRIMARY KEY AUTOINCREMENT,
    book_id  TEXT NOT NULL REFERENCES books(id) ON DELETE CASCADE,
    chapter  INTEGER NOT NULL,
    sentence INTEGER NOT NULL,
    kind     TEXT NOT NULL CHECK (kind IN ('bookmark', 'highlight')),
    created  REAL NOT NULL,
    UNIQUE (book_id, chapter, sentence, kind)
);
CREATE INDEX IF NOT EXISTS idx_marks_book ON marks(book_id);
"""


def connect() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH, timeout=15)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db() -> None:
    with connect() as conn:
        conn.executescript(_SCHEMA)


# ---------------------------------------------------------------- books

def save_book(book: dict) -> None:
    with connect() as conn:
        conn.execute(
            "INSERT INTO books (id, title, format, uploaded, pages, data) "
            "VALUES (?, ?, ?, ?, ?, ?) "
            "ON CONFLICT(id) DO UPDATE SET title=excluded.title, "
            "format=excluded.format, uploaded=excluded.uploaded, "
            "pages=excluded.pages, data=excluded.data",
            (
                book["id"],
                book["title"],
                book["format"],
                book["uploaded"],
                book.get("pages"),
                json.dumps(book, ensure_ascii=False),
            ),
        )


def load_book(book_id: str) -> dict | None:
    with connect() as conn:
        row = conn.execute(
            "SELECT data FROM books WHERE id = ?", (book_id,)
        ).fetchone()
    return json.loads(row["data"]) if row else None


def book_exists(book_id: str) -> bool:
    with connect() as conn:
        row = conn.execute(
            "SELECT 1 FROM books WHERE id = ?", (book_id,)
        ).fetchone()
    return row is not None


def delete_book(book_id: str) -> None:
    with connect() as conn:
        conn.execute("DELETE FROM books WHERE id = ?", (book_id,))


def all_books() -> list[dict]:
    with connect() as conn:
        rows = conn.execute("SELECT data FROM books ORDER BY uploaded").fetchall()
    return [json.loads(r["data"]) for r in rows]


# ------------------------------------------------------------- progress

def get_progress(book_id: str) -> dict | None:
    with connect() as conn:
        row = conn.execute(
            "SELECT chapter, sentence, updated FROM progress WHERE book_id = ?",
            (book_id,),
        ).fetchone()
    if row is None:
        return None
    return {"chapter": row["chapter"], "sentence": row["sentence"], "updated": row["updated"]}


def set_progress(book_id: str, chapter: int, sentence: int, updated: float) -> None:
    with connect() as conn:
        conn.execute(
            "INSERT INTO progress (book_id, chapter, sentence, updated) VALUES (?, ?, ?, ?) "
            "ON CONFLICT(book_id) DO UPDATE SET chapter=excluded.chapter, "
            "sentence=excluded.sentence, updated=excluded.updated",
            (book_id, chapter, sentence, updated),
        )


# ------------------------------------------------------------- settings

def get_settings() -> dict | None:
    with connect() as conn:
        row = conn.execute("SELECT value FROM settings WHERE key = 'prefs'").fetchone()
    if row is None:
        return None
    try:
        data = json.loads(row["value"])
    except json.JSONDecodeError:
        return None
    return data if isinstance(data, dict) else None


def put_settings(payload: dict) -> None:
    with connect() as conn:
        conn.execute(
            "INSERT INTO settings (key, value) VALUES ('prefs', ?) "
            "ON CONFLICT(key) DO UPDATE SET value = excluded.value",
            (json.dumps(payload, ensure_ascii=False),),
        )


# ---------------------------------------------------------------- marks

def list_marks(book_id: str, kind: str | None = None) -> list[dict]:
    q = "SELECT id, chapter, sentence, kind, created FROM marks WHERE book_id = ?"
    args: list = [book_id]
    if kind:
        q += " AND kind = ?"
        args.append(kind)
    q += " ORDER BY created"
    with connect() as conn:
        rows = conn.execute(q, args).fetchall()
    return [dict(r) for r in rows]


def add_mark(book_id: str, chapter: int, sentence: int, kind: str) -> dict | None:
    """Insert a mark; returns existing row if the same position already marked."""
    with connect() as conn:
        row = conn.execute(
            "SELECT id, chapter, sentence, kind, created FROM marks "
            "WHERE book_id = ? AND chapter = ? AND sentence = ? AND kind = ?",
            (book_id, chapter, sentence, kind),
        ).fetchone()
        if row:
            return dict(row)
        cur = conn.execute(
            "INSERT INTO marks (book_id, chapter, sentence, kind, created) "
            "VALUES (?, ?, ?, ?, ?)",
            (book_id, chapter, sentence, kind, time.time()),
        )
        return {
            "id": cur.lastrowid,
            "book_id": book_id,
            "chapter": chapter,
            "sentence": sentence,
            "kind": kind,
            "created": time.time(),
        }


def delete_mark(book_id: str, mark_id: int) -> bool:
    with connect() as conn:
        cur = conn.execute(
            "DELETE FROM marks WHERE id = ? AND book_id = ?", (mark_id, book_id)
        )
    return cur.rowcount > 0


# ------------------------------------------------------------- migration

def migrate_legacy(books_dir: Path) -> None:
    """Import legacy book.json/progress.json/.preferences.json into the DB.

    Removes the JSON files after a successful import; keeps original.* files.
    Safe to run repeatedly (no-op once migrated).
    """
    for meta_path in sorted(books_dir.glob("*/book.json")):
        try:
            book = json.loads(meta_path.read_text(encoding="utf-8"))
            if not isinstance(book, dict) or "id" not in book:
                raise ValueError("bad book.json")
            save_book(book)
            prog_path = meta_path.parent / "progress.json"
            if prog_path.exists():
                try:
                    prog = json.loads(prog_path.read_text(encoding="utf-8"))
                    if isinstance(prog, dict) and "chapter" in prog and "sentence" in prog:
                        set_progress(
                            book["id"],
                            int(prog["chapter"]),
                            int(prog["sentence"]),
                            float(prog.get("updated") or time.time()),
                        )
                except (json.JSONDecodeError, OSError, ValueError, TypeError):
                    pass
            meta_path.unlink()
            prog_path.unlink(missing_ok=True)
        except (json.JSONDecodeError, OSError, ValueError, KeyError, TypeError):
            # unreadable book.json: leave it in place, try again next boot
            continue

    pref_path = books_dir / ".preferences.json"
    if pref_path.exists():
        try:
            data = json.loads(pref_path.read_text(encoding="utf-8"))
            if isinstance(data, dict):
                put_settings(data)
        except (json.JSONDecodeError, OSError):
            pass
        pref_path.unlink(missing_ok=True)


def search_text(wanted: set[str], limit: int = 5) -> list[dict]:
    """Read-only: sentences in saved books containing the wanted words."""
    def strings(value):
        if isinstance(value, str):
            yield value
        elif isinstance(value, (list, dict)):
            for item in (value.values() if isinstance(value, dict) else value):
                yield from strings(item)

    need = min(2, len(wanted))
    found = {}
    if not need or not DB_PATH.exists():
        return []
    for book in all_books():
        for text in strings(book.get("chapters", [])):
            for sentence in re.split(r"(?<=[.!?])\s+", text):
                score = len(wanted & set(re.findall(r"\w+", sentence.casefold())))
                if score >= need:
                    found.setdefault(sentence.strip()[:300], (score, book.get("title", "")))
    best = sorted(found.items(), key=lambda kv: -kv[1][0])[:limit]
    return [{"book": title, "text": text} for text, (_, title) in best]
