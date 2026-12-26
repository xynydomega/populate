import tempfile
from pathlib import Path

from fastapi.testclient import TestClient

import app as appmod
from testutil import upload_book

tmp = Path(tempfile.mkdtemp())
fixture = tmp / "searchfix.txt"
fixture.write_text(
    "Chapter 1 The Cold\n\n"
    "The cold wind blew across the frozen lake. "
    "Nobody dared to swim in the cold water. "
    "A cold breeze rattled the windows at night.\n\n"
    "Chapter 2 The Brotherhood\n\n"
    "They met every Friday to discuss brotherhood ideals. "
    "The brotherhood grew stronger each year. "
    "Completely unrelated ending sentence here.",
    encoding="utf-8",
)

with TestClient(appmod.app) as client:
    book = upload_book(client, fixture.name, fixture.read_bytes(), "text/plain")
    bid = book["id"]
    assert len(book["chapters"]) == 2, book["chapters"]

    # known word -> matches with correct shape and in-range indices
    r = client.get(f"/api/books/{bid}/search", params={"q": "cold"})
    r.raise_for_status()
    data = r.json()
    assert data["query"] == "cold"
    assert data["total"] == 3, data["total"]
    assert len(data["matches"]) == 3, data["matches"]
    for m in data["matches"]:
        assert 0 <= m["chapter"] < 2, m
        assert m["sentence"] >= 0, m
        assert isinstance(m["title"], str) and m["title"], m
        assert "<mark>" in m["snippet"] and "cold" in m["snippet"].lower(), m["snippet"]
        assert m["page"] is None or isinstance(m["page"], int), m

    # all "cold" hits are in chapter 0
    assert all(m["chapter"] == 0 for m in data["matches"]), data["matches"]

    # case-insensitive
    r = client.get(f"/api/books/{bid}/search", params={"q": "COLD"})
    r.raise_for_status()
    assert r.json()["total"] == 3, r.json()["total"]

    # multi-word phrase spanning a sentence
    r = client.get(f"/api/books/{bid}/search", params={"q": "brotherhood grew"})
    r.raise_for_status()
    d = r.json()
    assert d["total"] == 1, d
    assert d["matches"][0]["chapter"] == 1, d["matches"]

    # no match -> empty list, total 0
    r = client.get(f"/api/books/{bid}/search", params={"q": "zzzznotfound"})
    r.raise_for_status()
    d = r.json()
    assert d["total"] == 0 and d["matches"] == [], d

    # limit respected
    r = client.get(f"/api/books/{bid}/search", params={"q": "cold", "limit": 2})
    r.raise_for_status()
    d = r.json()
    assert d["total"] == 3 and len(d["matches"]) == 2, d

    # empty / 1-char query -> 400
    r = client.get(f"/api/books/{bid}/search", params={"q": ""})
    assert r.status_code == 400, r.status_code
    r = client.get(f"/api/books/{bid}/search", params={"q": "x"})
    assert r.status_code == 400, r.status_code

    # missing book -> 404
    r = client.get("/api/books/no-such-book-id/search", params={"q": "cold"})
    assert r.status_code == 404, r.status_code

    # jump targets valid: fetch chapter and confirm sentence index exists
    m = data["matches"][0]
    r = client.get(f"/api/books/{bid}/chapters/{m['chapter']}")
    r.raise_for_status()
    ch = r.json()
    assert m["sentence"] < len(ch["sentences"]), (m, len(ch["sentences"]))
    assert "cold" in ch["sentences"][m["sentence"]].lower()

    client.delete(f"/api/books/{bid}")

print("ALL B3 TESTS PASSED")
