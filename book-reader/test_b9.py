from fastapi.testclient import TestClient

import app as appmod
from testutil import upload_book

SAMPLE = """<!DOCTYPE html>
<html>
<head><title>My HTML Book</title>
<style>h1 { color: red; }</style>
<script>console.log("ignore me");</script>
</head>
<body>
<nav><a href="/">Home</a> <a href="/about">About nav junk</a></nav>
<h1>Chapter One</h1>
<p>The eagle lands on the frozen lake at dawn.</p>
<p>Nobody dared to swim in the cold water.</p>
<h1>Chapter Two</h1>
<div><p>The brotherhood met every Friday.</p></div>
<p>Completely unrelated ending sentence here.</p>
<footer>Footer junk should be dropped</footer>
</body>
</html>"""

with TestClient(appmod.app) as client:
    # .html accepted, splits on h1 into2 chapters
    book = upload_book(client, "b9_test.html", SAMPLE.encode("utf-8"), "text/html")
    titles = [c["title"] for c in book["chapters"]]
    assert len(book["chapters"]) == 2, titles
    assert titles[0] == "Chapter One", titles
    assert titles[1] == "Chapter Two", titles

    # sentences extracted from paragraphs
    r = client.get(f"/api/books/{book['id']}/chapters/0")
    r.raise_for_status()
    ch = r.json()
    assert any("eagle" in s for s in ch["sentences"]), ch["sentences"]
    assert not any("console.log" in s for s in ch["sentences"]), "script must be dropped"
    assert not any("nav junk" in s for s in ch["sentences"]), "nav must be dropped"
    assert not any("Footer junk" in s for s in ch["sentences"]), "footer must be dropped"

    r = client.get(f"/api/books/{book['id']}/chapters/1")
    r.raise_for_status()
    ch1 = r.json()
    assert any("brotherhood" in s for s in ch1["sentences"]), ch1["sentences"]
    # nested div+p not double-counted
    joined = " ".join(ch1["sentences"])
    assert joined.count("brotherhood met every Friday") == 1, joined

    # search works over HTML book
    r = client.get(f"/api/books/{book['id']}/search", params={"q": "eagle"})
    r.raise_for_status()
    assert r.json()["total"] >= 1, r.json()

    # no-heading HTML -> falls back to text splitting (still parses)
    flat = b"<html><body><p>Chapter 1 Start</p><p>Sentence one is here. Sentence two is here.</p></body></html>"
    book2 = upload_book(client, "b9_flat.html", flat, "text/html")
    assert book2["chapters"], book2

    # .htm extension also accepted
    book3 = upload_book(client, "b9_alt.htm", SAMPLE.encode("utf-8"), "text/html")
    assert len(book3["chapters"]) == 2, book3

    # unsupported ext still rejected
    r = client.post("/api/books", files={"file": ("x.xyz", b"data", "application/octet-stream")})
    assert r.status_code == 400, r.status_code

    # cleanup
    for b in (book, book2, book3):
        client.delete(f"/api/books/{b['id']}")

print("ALL B9 TESTS PASSED")
