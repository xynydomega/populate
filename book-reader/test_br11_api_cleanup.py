from fastapi.testclient import TestClient

import app as appmod
from testutil import upload_book

with TestClient(appmod.app) as client:
    # 1. old global search endpoint is gone -> 404
    r = client.get("/api/search", params={"q": "hello"})
    assert r.status_code == 404, (r.status_code, r.text[:200])

    # 2. delete a book that never existed -> 404 (not 500)
    r = client.delete("/api/books/nope12345678")
    assert r.status_code == 404, (r.status_code, r.text[:200])

    # 3. normal flow still works: upload -> present -> delete -> gone
    book = upload_book(client, "b6_test.txt", b"Chapter 1 Hello\n\nHello world here.\n\nChapter 2 Done\n\nAll done now.")
    bid = book["id"]
    ids = [b["id"] for b in client.get("/api/books").json()]
    assert bid in ids, "uploaded book should be listed"

    r = client.delete(f"/api/books/{bid}")
    assert r.status_code == 200, (r.status_code, r.text[:200])
    assert r.json()["ok"] is True

    ids = [b["id"] for b in client.get("/api/books").json()]
    assert bid not in ids, "deleted book should be gone from list"

    # delete again -> 404
    r = client.delete(f"/api/books/{bid}")
    assert r.status_code == 404, (r.status_code, r.text[:200])

    # 4. per-book search (the real one) still works
    book = upload_book(
        client,
        "b6_search.txt",
        b"Chapter 1 The Cold\n\nThe eagle lands on the frozen lake at dawn.\n\nChapter 2 Other\n\nNothing here.",
    )
    r = client.get(f"/api/books/{book['id']}/search", params={"q": "eagle"})
    r.raise_for_status()
    assert r.json()["total"] >= 1, r.json()

    # 5. endpoint smoke: every route the frontend uses still responds
    assert client.get("/api/status").status_code == 200
    assert client.get("/api/settings").status_code == 200
    r = client.get(f"/api/books/{book['id']}/chapters/0")
    r.raise_for_status()
    assert r.json()["sentences"], r.json()
    r = client.put(f"/api/books/{book['id']}/progress", json={"chapter": 0, "sentence": 1})
    r.raise_for_status()

    # 6. error shape: all failures are {"detail": ...} (frontend reads .detail)
    r = client.get("/api/books/doesnotexist999/chapters/0")
    assert r.status_code == 404 and "detail" in r.json(), r.text[:200]

    # cleanup
    for bid in [b["id"] for b in client.get("/api/books").json()]:
        if bid in (book["id"],):
            client.delete(f"/api/books/{bid}")

print("ALL B6 TESTS PASSED")
