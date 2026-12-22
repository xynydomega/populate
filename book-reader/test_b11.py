"""B11 — Bookmarks + highlights (DB-backed marks)."""

from fastapi.testclient import TestClient

import app as appmod
import db as dbmod
from testutil import upload_book

PLAIN = """Chapter One\n\nThe eagle lands on the frozen lake at dawn.\nNobody dared to swim in the cold water.\n\nChapter Two\n\nThe brotherhood met every Friday.\n"""


def _create_book(client):
    r = client.post("/api/books", files={"file": ("b11.txt", PLAIN.encode(), "text/plain")})
    r.raise_for_status()
    started = r.json()
    book_id = started["id"]
    # wait ready
    import time
    deadline = time.time() + 30.0
    while True:
        st = client.get(f"/api/books/{book_id}/status").json()
        if st.get("status") == "ready":
            break
        if st.get("status") == "error":
            raise AssertionError(f"parse failed: {st.get('error')}")
        if time.time() > deadline:
            raise AssertionError("parse timed out")
        time.sleep(0.05)
    return book_id


with TestClient(appmod.app) as client:
    book_id = _create_book(client)

    # empty marks initially
    r = client.get(f"/api/books/{book_id}/marks")
    assert r.status_code == 200
    assert r.json()["bookmarks"] == []
    assert r.json()["highlights"] == []

    # add bookmark at chapter 0 sentence 0
    r = client.post(f"/api/books/{book_id}/marks", json={"chapter": 0, "sentence": 0, "kind": "bookmark"})
    assert r.status_code == 200
    mark = r.json()["mark"]
    assert mark["kind"] == "bookmark"
    assert mark["chapter"] == 0
    assert mark["sentence"] == 0
    assert mark["id"] is not None

    # dedupe: same position + kind returns existing mark
    r = client.post(f"/api/books/{book_id}/marks", json={"chapter": 0, "sentence": 0, "kind": "bookmark"})
    assert r.status_code == 200
    assert r.json()["mark"]["id"] == mark["id"]

    # add highlight at chapter 0 sentence 1
    r = client.post(f"/api/books/{book_id}/marks", json={"chapter": 0, "sentence": 1, "kind": "highlight"})
    assert r.status_code == 200
    hl_mark = r.json()["mark"]
    assert hl_mark["kind"] == "highlight"

    # list marks
    r = client.get(f"/api/books/{book_id}/marks")
    data = r.json()
    assert len(data["bookmarks"]) == 1
    assert len(data["highlights"]) == 1
    assert data["highlights"][0]["id"] == hl_mark["id"]

    # jump data: bookmark chapter/sentence valid
    bm = data["bookmarks"][0]
    assert bm["chapter"] < len(appmod.db.load_book(book_id)["chapters"])
    assert bm["sentence"] < len(appmod.db.load_book(book_id)["chapters"][bm["chapter"]]["sentences"])

    # delete bookmark
    r = client.delete(f"/api/books/{book_id}/marks/{mark['id']}")
    assert r.status_code == 200
    r = client.get(f"/api/books/{book_id}/marks")
    assert r.json()["bookmarks"] == []
    assert len(r.json()["highlights"]) == 1

    # delete nonexistent mark -> 404
    r = client.delete(f"/api/books/{book_id}/marks/999999")
    assert r.status_code == 404

    # invalid chapter -> 400
    r = client.post(f"/api/books/{book_id}/marks", json={"chapter": 99, "sentence": 0, "kind": "bookmark"})
    assert r.status_code == 400

    # invalid sentence -> 400
    r = client.post(f"/api/books/{book_id}/marks", json={"chapter": 0, "sentence": 99, "kind": "bookmark"})
    assert r.status_code == 400

print("ALL B11 TESTS PASSED")
