import json
from pathlib import Path

import httpx

from testutil import upload_book

BASE = "http://127.0.0.1:7860"

sample = Path(__file__).parent / "books" / "sample.txt"
book = upload_book(httpx, sample.name, sample.read_bytes(), "text/plain", base=BASE)
print("uploaded:", book["title"], "| chapters:", [c["title"] for c in book["chapters"]])
assert len(book["chapters"]) == 2, book

bid = book["id"]
r = httpx.get(f"{BASE}/api/books/{bid}/chapters/0")
r.raise_for_status()
ch = r.json()
print("ch0:", ch["title"], "| sentences:", len(ch["sentences"]))
assert ch["sentences"][0].startswith("It was a bright")

r = httpx.post(
    f"{BASE}/api/tts",
    json={"text": ch["sentences"][0], "voice": "en_US-lessac-medium", "speed": 1.0},
    timeout=120,
)
r.raise_for_status()
wav = r.content
print("wav bytes:", len(wav), "| starts with RIFF:", wav[:4])
assert wav[:4] == b"RIFF" and len(wav) > 10000

r = httpx.post(
    f"{BASE}/api/tts",
    json={"text": ch["sentences"][1], "voice": "en_US-amy-medium", "speed": 1.3},
    timeout=120,
)
r.raise_for_status()
print("amy wav bytes:", len(r.content))

Path(__file__).parent.joinpath("test_out.wav").write_bytes(wav)
print("saved test_out.wav")
print("ALL TESTS PASSED")
