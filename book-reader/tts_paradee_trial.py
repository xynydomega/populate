"""P0 trial: time Paradee against Piper. Not used by the app."""
import io, json, time, wave
from pathlib import Path
import numpy as np
import onnxruntime as ort
from misaki import en, espeak
import tts

DIR = Path(__file__).parent / "models" / "paradee"
TEXTS = [
    "Temperature is the degree of hotness or coldness of a body.",
    "Thermometry is the measurement of temperature, while calorimetry is the measurement of heat.",
    "At 100 degrees Celsius, pure water boils at a pressure of one atmosphere.",
]

t = time.time()
vocab = json.loads((DIR / "config.json").read_text(encoding="utf-8"))["vocab"]
session = ort.InferenceSession(str(DIR / "paradee_int8.onnx"), providers=["CPUExecutionProvider"])
g2p = en.G2P(trf=False, british=False, fallback=espeak.EspeakFallback(british=False))
print("paradee load %.1fs" % (time.time() - t))

def paradee(text):
    phonemes, _ = g2p(text)
    ids = [0] + [vocab[p] for p in phonemes if p in vocab] + [0]
    audio = session.run(None, {"input_ids": np.array([ids], np.int64), "speed": np.array([1.0], np.float32)})[0]
    return np.asarray(audio).reshape(-1)

tts.synthesize("Warm up.", "en_US-lessac-medium")
paradee("Warm up.")
parts = []
for text in TEXTS:
    t = time.time(); audio = paradee(text); took = time.time() - t
    parts.append(audio)
    print("paradee took %.1fs for %.1fs" % (took, len(audio) / 24000))
    t = time.time(); data = tts.synthesize(text, "en_US-lessac-medium"); took = time.time() - t
    with wave.open(io.BytesIO(data)) as w:
        print("piper   took %.1fs for %.1fs" % (took, w.getnframes() / w.getframerate()))

pcm = (np.clip(np.concatenate(parts), -1, 1) * 32767).astype("<i2")
with wave.open("paradee_sample.wav", "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(24000); w.writeframes(pcm.tobytes())
print("sample saved")
