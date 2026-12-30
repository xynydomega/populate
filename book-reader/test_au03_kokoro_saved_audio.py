"""AU03 tests: saved Kokoro audio is listed and playable."""

import tempfile
import time

from fastapi import FastAPI
from fastapi.testclient import TestClient

import audio_jobs
import tts

VOICE = "kokoro-af_heart"
BOOK = {"chapters": [{"sentences": ["Heat flows from hot to cold.", "***", "Temperature measures hotness."]}]}
URL = "/api/books/b1/chapters/0/parts/0/audio"


def app_for(folder):
    app = FastAPI()
    jobs = audio_jobs.register(app, lambda book_id: BOOK, folder)
    return TestClient(app), jobs


def wait_ready(client, url=URL):
    for _ in range(900):
        s = client.get(url, params={"voice": VOICE}).json()
        if s["state"] == "ready":
            return s
        assert s["state"] != "failed", s
        time.sleep(0.2)
    raise AssertionError("timed out waiting for audio")


def main():
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as folder:
        client, jobs = app_for(folder)

        # no saved audio yet
        saved = client.get("/api/books/b1/audio/saved").json()["saved"]
        assert saved == [], saved

        # generate a part
        client.post(URL, json={"voice": VOICE})
        wait_ready(client)

        # the saved part should now appear in the list
        saved = client.get("/api/books/b1/audio/saved").json()["saved"]
        assert len(saved) == 1, saved
        it = saved[0]
        assert it["chapter"] == 0 and it["part"] == 0 and it["voice"] == VOICE, it
        assert it["size_bytes"] > 0, it
        assert "/audio.mp3" in it["url"], it

        # the play URL returns the MP3
        mp3 = client.get(it["url"])
        assert mp3.status_code == 200 and len(mp3.content) > 5000, mp3.status_code

    print("ALL AU03 SAVED AUDIO TESTS PASSED")


if __name__ == "__main__":
    main()
