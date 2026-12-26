"""Paradee voice tests."""

import io
import wave

import tts


def frames(data):
    with wave.open(io.BytesIO(data)) as w:
        raw = w.readframes(w.getnframes())
        assert any(raw), "silent audio"
        return w.getnframes()


def main():
    v = "paradee-heart"
    assert v in tts.list_voices(), "Paradee model files missing from models/paradee"
    text = "At 100 degrees Celsius, pure water boils."
    assert frames(tts.synthesize(text, v)) > 24000
    print("ok synthesis")
    assert frames(tts.synthesize(text, v, 1 / 0.7)) > frames(tts.synthesize(text, v, 1 / 1.5))
    print("ok speed")
    long_text = "Temperature is the degree of hotness or coldness of a body " * 20
    assert frames(tts.synthesize(long_text, v)) > 24000 * 40
    print("ok long text")
    print("ALL PARADEE TESTS PASSED")


if __name__ == "__main__":
    main()
