import importlib.util
import io
import re
import threading
import urllib.request
import wave
from pathlib import Path

from piper import PiperVoice, SynthesisConfig

VOICES_DIR = Path(__file__).parent / "voices"

_BASE_URL = "https://huggingface.co/rhasspy/piper-voices/resolve/v1.0.0/"
_DEFAULT_VOICES = {
    "en_US-lessac-medium": "en/en_US/lessac/medium/en_US-lessac-medium",
    "en_US-amy-medium": "en/en_US/amy/medium/en_US-amy-medium",
}

_voice_cache: dict[str, PiperVoice] = {}
_locks: dict[str, threading.Lock] = {}
_kokoro_pipelines: dict = {}
_kokoro_lock = threading.Lock()


def ensure_voices() -> None:
    VOICES_DIR.mkdir(exist_ok=True)
    for name, relpath in _DEFAULT_VOICES.items():
        onnx = VOICES_DIR / f"{name}.onnx"
        cfg = VOICES_DIR / f"{name}.onnx.json"
        if onnx.exists() and onnx.stat().st_size > 1_000_000 and cfg.exists() and cfg.stat().st_size > 100:
            continue
        for suffix, min_size in ((".onnx", 1_000_000), (".onnx.json", 100)):
            dest = VOICES_DIR / f"{name}{suffix}"
            if dest.exists() and dest.stat().st_size >= min_size:
                continue
            url = f"{_BASE_URL}{relpath}{suffix}"
            tmp = dest.with_suffix(dest.suffix + ".part")
            for attempt in range(5):
                try:
                    urllib.request.urlretrieve(url, tmp)
                    if tmp.stat().st_size >= min_size:
                        tmp.replace(dest)
                        break
                except OSError:
                    if attempt == 4:
                        raise
            else:
                if tmp.exists():
                    tmp.unlink()


def list_voices() -> list[str]:
    """List all available voices (Piper + Kokoro)."""
    voices = []
    if VOICES_DIR.exists():
        voices.extend(sorted(p.stem for p in VOICES_DIR.glob("*.onnx")))
    voices.extend(list_kokoro_voices())
    voices.extend(list_paradee_voices())
    return voices


def _get_voice(name: str) -> PiperVoice:
    if name not in _voice_cache:
        path = VOICES_DIR / f"{name}.onnx"
        if not path.exists():
            raise ValueError(f"Unknown voice: {name}")
        _voice_cache[name] = PiperVoice.load(path)
        _locks[name] = threading.Lock()
    return _voice_cache[name]


def synthesize(text: str, voice_name: str, length_scale: float = 1.0) -> bytes:
    """Generate speech using either Piper or Kokoro backend based on voice name."""
    if voice_name == PARADEE_VOICE:
        return synthesize_paradee(text, length_scale)
    if voice_name.startswith("kokoro-"):
        return synthesize_kokoro(text, voice_name, length_scale)
    else:
        voice = _get_voice(voice_name)
        length_scale = max(0.5, min(1.8, length_scale))
        buf = io.BytesIO()
        with wave.open(buf, "wb") as wf:
            with _locks[voice_name]:
                voice.synthesize_wav(text, wf, SynthesisConfig(length_scale=length_scale))
        return buf.getvalue()


_ABBREVIATIONS = [
    "mr.", "mrs.", "ms.", "dr.", "prof.", "sr.", "jr.", "st.", "vs.", "etc.",
    "e.g.", "i.e.", "no.", "fig.", "vol.", "pp.", "approx.", "dept.", "est.",
    "inc.", "ltd.", "co.", "corp.", "u.s.", "a.m.", "p.m.", "jan.", "feb.",
    "mar.", "apr.", "jun.", "jul.", "aug.", "sep.", "sept.", "oct.", "nov.", "dec.",
]

_protect_re = re.compile(
    r"\b(?:" + "|".join(re.escape(a) for a in sorted(_ABBREVIATIONS, key=len, reverse=True)) + r")",
    re.IGNORECASE,
)
_split_re = re.compile(r"(?<=[.!?…])\s+(?=[\"“(\[]?[A-Z0-9])")


def _protect(text: str) -> tuple[str, dict[str, str]]:
    mapping: dict[str, str] = {}

    def repl(m: re.Match) -> str:
        key = f"ZXQQ{len(mapping)}QXZ"
        mapping[key] = m.group(0)
        return key

    return _protect_re.sub(repl, text), mapping


def _restore(text: str, mapping: dict[str, str]) -> str:
    for key, original in mapping.items():
        text = text.replace(key, original)
    return text


def split_sentences(text: str, max_chars: int = 380) -> list[str]:
    if not text:
        return []
    result: list[str] = []
    for para in re.split(r"\n[ \t]*\n", text):
        para = re.sub(r"[ \t]*\n[ \t]*", " ", para)
        para = re.sub(r"\s+", " ", para).strip()
        if not para:
            continue
        protected, mapping = _protect(para)
        parts = _split_re.split(protected)
        for part in parts:
            part = part.strip()
            while len(part) > max_chars:
                cut = part.rfind(" ", 0, max_chars)
                if cut < max_chars // 2:
                    cut = max_chars
                piece, part = part[:cut].strip(), part[cut:].strip()
                if piece:
                    result.append(_restore(piece, mapping))
            if part:
                result.append(_restore(part, mapping))
    return [s for s in result if s]


# Kokoro TTS Backend
_KOKORO_VOICES = ("af_heart", "am_adam", "bf_emma")  # first letter = accent
_KOKORO_RATE = 24000


def kokoro_available() -> bool:
    """True if the kokoro package is installed (does not load the model)."""
    return importlib.util.find_spec("kokoro") is not None


def list_kokoro_voices() -> list[str]:
    if not kokoro_available():
        return []
    return [f"kokoro-{v}" for v in _KOKORO_VOICES]


def synthesize_kokoro(text: str, voice_name: str, length_scale: float = 1.0) -> bytes:
    """Return a 16-bit mono WAV spoken by a Kokoro voice."""
    voice_id = voice_name.removeprefix("kokoro-")
    if voice_id not in _KOKORO_VOICES:
        raise ValueError(f"Unknown Kokoro voice: {voice_name}")
    if not kokoro_available():
        raise ValueError("Kokoro TTS backend is not available")

    import numpy as np
    from kokoro import KPipeline

    speed = max(0.5, min(2.0, 1.0 / length_scale))
    with _kokoro_lock:
        lang = voice_id[0]
        if lang not in _kokoro_pipelines:
            _kokoro_pipelines[lang] = KPipeline(lang_code=lang, repo_id="hexgrad/Kokoro-82M")
        results = _kokoro_pipelines[lang](text, voice=voice_id, speed=speed)
        chunks = [np.asarray(r.audio) for r in results if r.audio is not None]
    if not chunks:
        raise ValueError("Kokoro produced no audio")

    pcm = (np.clip(np.concatenate(chunks), -1.0, 1.0) * 32767).astype("<i2")
    buf = io.BytesIO()
    with wave.open(buf, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(_KOKORO_RATE)
        wf.writeframes(pcm.tobytes())
    return buf.getvalue()


# Paradee backend (small single-voice model distilled from Kokoro af_heart)
PARADEE_VOICE = "paradee-heart"
_PARADEE_DIR = Path(__file__).parent / "models" / "paradee"
_paradee = None
_paradee_lock = threading.Lock()


def list_paradee_voices() -> list[str]:
    ready = (_PARADEE_DIR / "paradee_int8.onnx").exists() and (_PARADEE_DIR / "config.json").exists()
    return [PARADEE_VOICE] if ready and importlib.util.find_spec("misaki") else []


def synthesize_paradee(text: str, length_scale: float = 1.0) -> bytes:
    """Return a 16-bit mono WAV spoken by Paradee."""
    global _paradee
    if not list_paradee_voices():
        raise ValueError("Paradee voice is not available")

    import json
    import numpy as np

    speed = np.array([max(0.5, min(2.0, 1.0 / length_scale))], np.float32)
    with _paradee_lock:
        if _paradee is None:
            import onnxruntime as ort
            from misaki import en, espeak

            vocab = json.loads((_PARADEE_DIR / "config.json").read_text(encoding="utf-8"))["vocab"]
            session = ort.InferenceSession(str(_PARADEE_DIR / "paradee_int8.onnx"), providers=["CPUExecutionProvider"])
            g2p = en.G2P(trf=False, british=False, fallback=espeak.EspeakFallback(british=False))
            _paradee = (vocab, session, g2p)
        vocab, session, g2p = _paradee

        phonemes = g2p(text)[0]
        chunks = []
        while phonemes.strip():
            cut = len(phonemes)
            if cut > 500:  # model limit is 512 tokens
                cut = phonemes.rfind(" ", 0, 500)
                cut = cut if cut > 0 else 500
            ids = [0] + [vocab[c] for c in phonemes[:cut] if c in vocab] + [0]
            phonemes = phonemes[cut:]
            out = session.run(None, {"input_ids": np.array([ids], np.int64), "speed": speed})[0]
            chunks.append(np.asarray(out).reshape(-1))
    if not chunks:
        raise ValueError("Paradee produced no audio")

    pcm = (np.clip(np.concatenate(chunks), -1.0, 1.0) * 32767).astype("<i2")
    buf = io.BytesIO()
    with wave.open(buf, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(24000)
        wf.writeframes(pcm.tobytes())
    return buf.getvalue()
