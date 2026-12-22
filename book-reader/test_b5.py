import sys

from fastapi.testclient import TestClient

import app as appmod

with TestClient(appmod.app) as client:
    orig = appmod.MAX_UPLOAD_BYTES
    books_before = set(b["id"] for b in client.get("/api/books").json())

    try:
        # lower the cap so we don't allocate 200MB in a test
        appmod.MAX_UPLOAD_BYTES = 10

        # oversize -> 413, no book dir created
        r = client.post("/api/books", files={"file": ("big.txt", b"0123456789A", "text/plain")})
        assert r.status_code == 413, (r.status_code, r.text[:200])
        books_after = set(b["id"] for b in client.get("/api/books").json())
        assert books_after == books_before, "oversize upload must not create a book"

        # exactly at limit -> accepted (not 413)
        r = client.post("/api/books", files={"file": ("edge.txt", b"0123456789", "text/plain")})
        assert r.status_code != 413, r.text[:200]

        # empty file -> 400 (no dir left behind)
        r = client.post("/api/books", files={"file": ("empty.txt", b"", "text/plain")})
        assert r.status_code == 400, (r.status_code, r.text[:200])

        # unsupported extension -> 400
        r = client.post("/api/books", files={"file": ("evil.exe", b"MZ", "application/octet-stream")})
        assert r.status_code == 400, (r.status_code, r.text[:200])
    finally:
        appmod.MAX_UPLOAD_BYTES = orig

    # normal small TXT upload still works (async parse path)
    from testutil import upload_book

    book = upload_book(client, "b5_test.txt", b"Chapter One Hello world.\n\nChapter Two Done.")
    assert book["chapters"], book

    # default cap is 200 MB
    assert appmod.MAX_UPLOAD_BYTES == 200 * 1024 * 1024, appmod.MAX_UPLOAD_BYTES

print("ALL B5 TESTS PASSED")
