"""BR21 paste text: a pasted .txt becomes a readable, speakable book; paste UI exists."""

from pathlib import Path

from fastapi.testclient import TestClient

import app as appmod
from testutil import upload_book

PASTE = """The eagle lands on the frozen lake at dawn.
Nobody dared to swim in the cold water.
Heat capacity is the heat needed to raise temperature by one kelvin.
Viscosity describes how thick a fluid is when it flows.
"""

with TestClient(appmod.app) as client:
    # the exact file the paste box builds: <title>.txt, text/plain
    book = upload_book(client, "Pasted text.txt", PASTE.encode("utf-8"), "text/plain")
    assert book["title"] == "Pasted text", book["title"]
    assert book["chapters"], book

    r = client.get(f"/api/books/{book['id']}/chapters/0")
    r.raise_for_status()
    ch = r.json()
    joined = " ".join(ch["sentences"]).lower()
    assert "eagle" in joined and "viscosity" in joined, ch["sentences"]
    assert len(ch["sentences"]) >= 3, ch["sentences"]  # one per line at least

    # search works over a pasted book
    r = client.get(f"/api/books/{book['id']}/search", params={"q": "eagle"})
    r.raise_for_status()
    assert r.json()["total"] >= 1, r.json()

    # empty paste is rejected by the UI (JS), server still requires a file
    r = client.post("/api/books", files={"file": ("", b"", "text/plain")})
    assert r.status_code in (400, 413, 422), r.status_code

    client.delete(f"/api/books/{book['id']}")

# --- paste box UI (static check, BR18 style) ---
html = (Path(__file__).parent / "static" / "index.html").read_text(encoding="utf-8")
for element_id in ("pasteBtn", "pasteModal", "pasteTitle", "pasteText",
                   "pasteAddBtn", "pasteCancelBtn"):
    assert f'id="{element_id}"' in html, f"missing #{element_id}"
assert html.count("paste-open") >= 3, "paste buttons missing from header/empty state"
assert "new File([text]" in html, "paste must build a .txt File"
assert "uploadFile(file)" in html, "paste must reuse the upload flow"
assert "uploadFile" in html.split("pasteAddBtn")[1], "Add button must call uploadFile"

print("BR21 PASTE TEXT TESTS PASSED")
