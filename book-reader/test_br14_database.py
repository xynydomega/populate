import json
import shutil
import time
from pathlib import Path

from fastapi.testclient import TestClient

import app as appmod
import db as dbmod

LEGACY_ID = "legacy0000001"

with TestClient(appmod.app) as client:
    # ---- migration: build a legacy book.json + progress.json dir ----
    legacy_dir = appmod.BOOKS_DIR / LEGACY_ID
    legacy_dir.mkdir(exist_ok=True)
    book = {
        "id": LEGACY_ID,
        "title": "Legacy Book",
        "format": "txt",
        "uploaded": time.time(),
        "pages": None,
        "chapters": [
            {
                "title": "Chapter 1",
                "text": "Hello world.",
                "sentences": ["Hello world."],
                "sentence_pages": None,
            }
        ],
    }
    (legacy_dir / "book.json").write_text(
        json.dumps(book, ensure_ascii=False), encoding="utf-8"
    )
    (legacy_dir / "progress.json").write_text(
        json.dumps({"chapter": 0, "sentence": 0, "updated": time.time()}),
        encoding="utf-8",
    )
    (legacy_dir / "original.txt").write_bytes(b"Hello world.")

    # corrupt legacy book next to it -> left in place, no crash
    bad_dir = appmod.BOOKS_DIR / "legacybad00001"
    bad_dir.mkdir(exist_ok=True)
    (bad_dir / "book.json").write_text("{broken", encoding="utf-8")

    dbmod.migrate_legacy(appmod.BOOKS_DIR)

    # migrated: book + progress in DB, JSON files gone, original kept
    assert dbmod.book_exists(LEGACY_ID), "legacy book must be in DB"
    assert not (legacy_dir / "book.json").exists(), "book.json removed after migration"
    assert not (legacy_dir / "progress.json").exists(), "progress.json removed"
    assert (legacy_dir / "original.txt").exists(), "original file kept for OCR re-parse"
    assert dbmod.get_progress(LEGACY_ID)["chapter"] == 0

    # corrupt dir untouched (retry next boot)
    assert (bad_dir / "book.json").exists(), "corrupt book.json must be left in place"

    # API sees the migrated book
    r = client.get(f"/api/books/{LEGACY_ID}")
    r.raise_for_status()
    assert r.json()["title"] == "Legacy Book"
    assert r.json()["progress"] is not None

    # status endpoint says ready
    r = client.get(f"/api/books/{LEGACY_ID}/status")
    assert r.json()["status"] == "ready"

    # idempotent: second run is a no-op
    dbmod.migrate_legacy(appmod.BOOKS_DIR)
    assert dbmod.book_exists(LEGACY_ID)

    # save/load roundtrip through the DB
    book["title"] = "Renamed"
    dbmod.save_book(book)
    assert dbmod.load_book(LEGACY_ID)["title"] == "Renamed"

    # progress roundtrip
    dbmod.set_progress(LEGACY_ID, 0, 0, time.time())
    assert dbmod.get_progress(LEGACY_ID) is not None

    # delete cascades: book + progress gone; original dir removed by API
    r = client.delete(f"/api/books/{LEGACY_ID}")
    r.raise_for_status()
    assert not dbmod.book_exists(LEGACY_ID)
    assert dbmod.get_progress(LEGACY_ID) is None
    assert not legacy_dir.exists()

    # cleanup corrupt fixture
    shutil.rmtree(bad_dir, ignore_errors=True)

    # DB file lives next to the app (single database for everything)
    assert dbmod.DB_PATH.exists(), dbmod.DB_PATH

print("ALL B8 TESTS PASSED")
