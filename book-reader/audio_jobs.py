"""P2: generate Kokoro audio part by part in the background and save it as MP3.

Files are the state: audio/<book>/<voice>/<chapter>-<part>-<texthash>.mp3 + .json
The waiting list is kept in audio/queue.json so it survives a restart.
"""

import hashlib
import io
import json
import logging
import os
import threading
import wave
from pathlib import Path

from fastapi import HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel

import tts
from parts import split_parts

AUDIO_DIR = Path(os.environ.get("AUDIO_DIR") or Path(__file__).parent / "audio")
BITRATE_KBPS = 48

log = logging.getLogger("audio_jobs")


class AudioRequest(BaseModel):
    voice: str


class AudioJobs:
    def __init__(self, load_book, audio_dir: Path = AUDIO_DIR):
        self.load_book = load_book
        self.dir = Path(audio_dir)
        self.queue: list[tuple] = []  # (book_id, chapter, part, voice)
        self.current = None
        self.progress = (0, 0)
        self.errors: dict = {}
        self.cv = threading.Condition()
        self.thread = None
        saved = self.dir / "queue.json"
        if saved.exists():
            try:
                self.queue = [tuple(j) for j in json.loads(saved.read_text(encoding="utf-8"))]
            except (ValueError, TypeError):
                log.warning("Ignoring unreadable queue.json")
        if self.queue:
            self.start()

    # ---- helpers
    def sentences(self, book_id, chapter, part):
        book = self.load_book(book_id)
        if not 0 <= chapter < len(book["chapters"]):
            raise HTTPException(404, "Chapter not found")
        sents = book["chapters"][chapter]["sentences"]
        parts = split_parts(sents)
        if not 0 <= part < len(parts):
            raise HTTPException(404, "Part not found")
        return sents[parts[part]["start"]:parts[part]["end"]], parts[part]["start"]

    def paths(self, job, sentences):
        book_id, chapter, part, voice = job
        digest = hashlib.sha1("\n".join(sentences).encode("utf-8")).hexdigest()[:10]
        base = self.dir / book_id / voice / f"{chapter}-{part}-{digest}"
        return base.with_suffix(".mp3"), base.with_suffix(".json")

    def list_saved_audio(self, book_id):
        """List every saved MP3 part for a book, with a play URL per row."""
        book_dir = self.dir / book_id
        result = []
        if not book_dir.exists():
            return result
        for voice_dir in sorted(book_dir.iterdir()):
            if not voice_dir.is_dir():
                continue
            voice = voice_dir.name
            for mp3 in sorted(voice_dir.glob("*.mp3")):
                stem = mp3.stem
                parts = stem.split("-", 2)
                if len(parts) < 3:
                    continue
                try:
                    chapter = int(parts[0])
                    part = int(parts[1])
                except ValueError:
                    continue
                result.append({
                    "chapter": chapter,
                    "part": part,
                    "voice": voice,
                    "size_bytes": mp3.stat().st_size,
                    "url": f"/api/books/{book_id}/chapters/{chapter}/parts/{part}/audio.mp3?voice={voice}",
                })
        result.sort(key=lambda r: (r["chapter"], r["part"], r["voice"]))
        return result

    def _save_queue(self):  # call while holding self.cv
        jobs = ([self.current] if self.current else []) + self.queue
        self.dir.mkdir(parents=True, exist_ok=True)
        tmp = self.dir / "queue.json.tmp"
        tmp.write_text(json.dumps(jobs), encoding="utf-8")
        os.replace(tmp, self.dir / "queue.json")

    # ---- public
    def status(self, job):
        sentences, first = self.sentences(*job[:3])
        mp3, meta = self.paths(job, sentences)
        if mp3.exists() and meta.exists():
            info = json.loads(meta.read_text(encoding="utf-8"))
            return {"state": "ready", "first_sentence": first, "timings": info["timings"],
                    "bytes": mp3.stat().st_size}
        with self.cv:
            if job == self.current:
                return {"state": "generating", "done": self.progress[0], "total": self.progress[1]}
            if job in self.queue:
                return {"state": "queued", "position": self.queue.index(job) + 1}
            if job in self.errors:
                return {"state": "failed", "error": self.errors[job]}
        return {"state": "missing"}

    def request(self, job):
        """Queue a part. The latest request goes first (it is what the reader is on)."""
        if job[3] not in tts.list_kokoro_voices():
            raise HTTPException(400, "Choose a Kokoro voice")
        now = self.status(job)
        if now["state"] in ("ready", "generating"):
            return now
        with self.cv:
            if job in self.queue:
                self.queue.remove(job)
            self.queue.insert(0, job)
            self.errors.pop(job, None)
            self._save_queue()
            self.cv.notify()
        self.start()
        return self.status(job)

    def start(self):
        if not self.thread or not self.thread.is_alive():
            self.thread = threading.Thread(target=self._run, daemon=True)
            self.thread.start()

    # ---- worker
    def _run(self):
        while True:
            with self.cv:
                while not self.queue:
                    self.cv.wait()
                self.current = self.queue.pop(0)
                self.progress = (0, 0)
            job = self.current
            try:
                self._generate(job)
            except Exception as e:
                log.exception("Audio job %s failed", job)
                self.errors[job] = str(getattr(e, "detail", e))
            with self.cv:
                self.current = None
                self._save_queue()

    def _generate(self, job):
        import lameenc

        sentences, _ = self.sentences(*job[:3])
        mp3, meta = self.paths(job, sentences)
        if mp3.exists() and meta.exists():
            return
        pcm, timings, rate, frames = [], [], 24000, 0
        for i, sentence in enumerate(sentences):
            self.progress = (i, len(sentences))
            timings.append(round(frames / rate, 2))  # start time of this sentence
            if not any(c.isalnum() for c in sentence):
                continue  # nothing to speak
            with wave.open(io.BytesIO(tts.synthesize(sentence, job[3]))) as w:
                rate = w.getframerate()
                pcm.append(w.readframes(w.getnframes()))
                frames += w.getnframes()
        if not pcm:
            raise ValueError("Nothing to speak in this part")

        enc = lameenc.Encoder()
        enc.set_bit_rate(BITRATE_KBPS)
        enc.set_in_sample_rate(rate)
        enc.set_channels(1)
        enc.set_quality(2)
        data = enc.encode(b"".join(pcm)) + enc.flush()

        mp3.parent.mkdir(parents=True, exist_ok=True)
        for path, content in ((mp3, bytes(data)), (meta, json.dumps({"timings": timings}).encode())):
            tmp = path.with_name(path.name + ".tmp")
            tmp.write_bytes(content)
            os.replace(tmp, path)


def register(app, load_book, audio_dir: Path = AUDIO_DIR):
    jobs = AudioJobs(load_book, audio_dir)

    @app.get("/api/books/{book_id}/chapters/{index}/parts")
    def list_parts(book_id: str, index: int):
        book = load_book(book_id)
        if not 0 <= index < len(book["chapters"]):
            raise HTTPException(404, "Chapter not found")
        return {"parts": split_parts(book["chapters"][index]["sentences"])}

    base = "/api/books/{book_id}/chapters/{index}/parts/{part}/audio"

    @app.post(base)
    def request_audio(book_id: str, index: int, part: int, req: AudioRequest):
        return jobs.request((book_id, index, part, req.voice))

    @app.get(base)
    def audio_status(book_id: str, index: int, part: int, voice: str):
        if voice not in tts.list_kokoro_voices():
            raise HTTPException(400, "Choose a Kokoro voice")
        return jobs.status((book_id, index, part, voice))

    @app.get(base + ".mp3")
    def audio_file(book_id: str, index: int, part: int, voice: str):
        if voice not in tts.list_kokoro_voices():
            raise HTTPException(400, "Choose a Kokoro voice")
        sentences, _ = jobs.sentences(book_id, index, part)
        mp3, _meta = jobs.paths((book_id, index, part, voice), sentences)
        if not mp3.exists():
            raise HTTPException(404, "Audio not generated yet")
        return FileResponse(mp3, media_type="audio/mpeg")

    @app.get("/api/books/{book_id}/audio/saved")
    def audio_saved(book_id: str):
        return {"saved": jobs.list_saved_audio(book_id)}

    return jobs
