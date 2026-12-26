import tempfile
from pathlib import Path

from fastapi.testclient import TestClient

import app as appmod
from testutil import upload_book

sample = Path(__file__).parent / "books" / "sample.txt"
tmp = Path(tempfile.mkdtemp())
multi = tmp / "multi.txt"
multi.write_text(
    "Chapter 1 Start\n\n"
    + " ".join(f"Sentence number {i} is here." for i in range(10)),
    encoding="utf-8",
)

with TestClient(appmod.app) as client:
    # fresh upload -> no progress
    book = upload_book(client, multi.name, multi.read_bytes(), "text/plain")
    bid = book["id"]
    assert book["progress"] is None, book["progress"]
    assert all(isinstance(c["sentences"], int) for c in book["chapters"]), book["chapters"]
    total0 = book["chapters"][0]["sentences"]
    assert total0 >= 5, total0

    # save progress -> roundtrip through GET and list
    r = client.put(f"/api/books/{bid}/progress", json={"chapter": 0, "sentence": 3})
    r.raise_for_status()
    saved = r.json()["progress"]
    assert saved["chapter"] == 0 and saved["sentence"] == 3, saved

    r = client.get(f"/api/books/{bid}")
    assert r.json()["progress"]["chapter"] == 0
    assert r.json()["progress"]["sentence"] == 3

    r = client.get("/api/books")
    listed = [b for b in r.json() if b["id"] == bid][0]
    assert listed["progress"]["sentence"] == 3

    # out-of-range chapter -> 400; oversized sentence -> clamped to last
    r = client.put(f"/api/books/{bid}/progress", json={"chapter": 99, "sentence": 0})
    assert r.status_code == 400, r.status_code
    r = client.put(f"/api/books/{bid}/progress", json={"chapter": 0, "sentence": 99999})
    r.raise_for_status()
    assert r.json()["progress"]["sentence"] == total0 - 1, r.json()

    # start over -> {0,0} saved (client "Start over" behavior)
    r = client.put(f"/api/books/{bid}/progress", json={"chapter": 0, "sentence": 0})
    r.raise_for_status()
    assert r.json()["progress"]["chapter"] == 0 and r.json()["progress"]["sentence"] == 0

    # progress lives in the DB -> delete removes the row (dir may hold original file only)
    import db as dbmod

    assert dbmod.get_progress(bid) is not None
    r = client.delete(f"/api/books/{bid}")
    r.raise_for_status()
    assert dbmod.get_progress(bid) is None, "progress row must cascade-delete"
    assert not dbmod.book_exists(bid)

    # book without progress.json -> progress null, no errors
    book = upload_book(client, sample.name, sample.read_bytes(), "text/plain")
    assert book["progress"] is None
    assert len(book["chapters"]) == 2
    client.delete(f"/api/books/{book['id']}")

print("ALL B2 TESTS PASSED")
