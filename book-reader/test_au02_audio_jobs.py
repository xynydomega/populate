"""P2 tests: background audio generation. Uses a temporary folder, never the library."""

import tempfile
import time

from fastapi import FastAPI
from fastapi.testclient import TestClient

import audio_jobs
import tts

VOICE = "kokoro-af_heart"
BOOK = {"chapters": [{"sentences": ["Heat flows from hot to cold.", "***", "Temperature measures hotness."]}]}
URL = "/api/books/b1/chapters/0/parts/0/audio"


def wait_ready(client, url=URL):
    for _ in range(900):
        s = client.get(url, params={"voice": VOICE}).json()
        if s["state"] == "ready":
            return s
        assert s["state"] != "failed", s
        time.sleep(0.2)
    raise AssertionError("timed out")


def app_for(folder):
    app = FastAPI()
    jobs = audio_jobs.register(app, lambda book_id: BOOK, folder)
    return TestClient(app), jobs


def main():
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as folder:
        client, jobs = app_for(folder)
        assert client.get(URL, params={"voice": VOICE}).json()["state"] == "missing"
        assert client.post(URL, json={"voice": "paradee-heart"}).status_code == 400
        client.post(URL, json={"voice": VOICE})
        s = wait_ready(client)
        assert len(s["timings"]) == 3 and s["timings"][0] == 0 and s["timings"][2] > 0, s
        mp3 = client.get(URL + ".mp3", params={"voice": VOICE})
        assert mp3.status_code == 200 and len(mp3.content) > 5000
        print("ok generate and download")

        real, calls = tts.synthesize, []
        tts.synthesize = lambda *a: calls.append(a) or real(*a)
        assert client.post(URL, json={"voice": VOICE}).json()["state"] == "ready" and not calls
        print("ok reuse without regenerating")

        BOOK["chapters"][0]["sentences"][0] = "The text has changed."
        assert client.get(URL, params={"voice": VOICE}).json()["state"] == "missing"
        print("ok changed text is not served old audio")

        # restart: a saved waiting list is picked up again
        (jobs.dir / "queue.json").write_text('[["b1", 0, 0, "%s"]]' % VOICE, encoding="utf-8")
        client2, _ = app_for(folder)
        wait_ready(client2)
        print("ok resumes after restart")
        tts.synthesize = real
    print("ALL P2 AUDIO JOB TESTS PASSED")


if __name__ == "__main__":
    main()
