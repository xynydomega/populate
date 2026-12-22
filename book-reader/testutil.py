"""Shared helper for tests against the async parse API (B1e).

POST /api/books now returns {id, status: "parsing"} immediately; parsing
finishes in a background task. upload_book() posts, polls /status until
ready, then returns the full book summary (same shape the sync API used to
return). Works with fastapi TestClient and the httpx module alike.
"""

import time


def upload_book(
    client,
    filename,
    content,
    content_type="application/octet-stream",
    timeout=180.0,
    base="",
):
    r = client.post(base + "/api/books", files={"file": (filename, content, content_type)})
    r.raise_for_status()
    started = r.json()
    book_id = started["id"]
    deadline = time.time() + timeout
    while True:
        st = client.get(base + f"/api/books/{book_id}/status").json()
        status = st.get("status")
        if status == "ready":
            break
        if status == "error":
            raise AssertionError(f"parse failed: {st.get('error')}")
        if time.time() > deadline:
            raise AssertionError(f"parse timed out after {timeout}s")
        time.sleep(0.05)
    r = client.get(base + f"/api/books/{book_id}")
    r.raise_for_status()
    return r.json()
