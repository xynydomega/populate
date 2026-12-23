"""P0 Kokoro TTS tests. Fails (does not skip) if Kokoro is missing."""

import io
import wave

import tts

VOICES = ["kokoro-af_heart", "kokoro-am_adam", "kokoro-bf_emma"]
TEXT = "Temperature is the degree of hotness or coldness of a body."


def frames(data):
    with wave.open(io.BytesIO(data)) as w:
        assert (w.getnchannels(), w.getsampwidth()) == (1, 2)
        raw = w.readframes(w.getnframes())
        assert any(raw), "silent audio"
        return w.getnframes()


def main():
    assert tts.kokoro_available(), "kokoro is not installed: use .venv312"
    assert all(v in tts.list_voices() for v in VOICES)
    for voice in VOICES:
        assert frames(tts.synthesize(TEXT, voice)) > 24000, voice
        print("ok", voice)
    slow = frames(tts.synthesize(TEXT, VOICES[0], 1 / 0.7))
    fast = frames(tts.synthesize(TEXT, VOICES[0], 1 / 1.5))
    assert slow > fast, "speed has no effect"
    print("ok speed")
    try:
        tts.synthesize(TEXT, "kokoro-nope")
    except ValueError:
        print("ok unknown voice")
    else:
        raise AssertionError("unknown voice accepted")
    tts.ensure_voices()
    assert frames(tts.synthesize(TEXT, "en_US-lessac-medium")) > 0
    print("ok piper")
    print("ALL P0 KOKORO TESTS PASSED")


if __name__ == "__main__":
    main()
