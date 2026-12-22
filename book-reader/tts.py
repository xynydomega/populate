import io
import re
import threading
import urllib.request
import wave
from pathlib import Path
from typing import Optional, Tuple, Dict

from piper import PiperVoice, SynthesisConfig

try:
    from kokoro import KPipeline
    _KOKORO_AVAILABLE = True
except ImportError:
    _KOKORO_AVAILABLE = False

VOICES_DIR = Path(__file__).parent / "voices"

_BASE_URL = "https://huggingface.co/rhasspy/piper-voices/resolve/v1.0.0/"
_DEFAULT_VOICES = {
    "en_US-lessac-medium": "en/en_US/lessac/medium/en_US-lessac-medium",
    "en_US-amy-medium": "en/en_US/amy/medium/en_US-amy-medium",
}

_voice_cache: dict[str, PiperVoice] = {}
_locks: dict[str, threading.Lock] = {}
_kokoro_pipeline: Optional[KPipeline] = None
_kokoro_lock: threading.Lock = threading.Lock()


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
    voices.extend(list_kokoro_voices().keys())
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
_KOKORO_VOICES = ["am-male", "af-male", "bf-female"]

def _get_kokoro_pipeline() -> Optional[KPipeline]:
    """Lazy-load Kokoro pipeline on first use."""
    global _kokoro_pipeline
    with _kokoro_lock:
        if _kokoro_pipeline is None:
            if not _KOKORO_AVAILABLE:
                return None
            try:
                _kokoro_pipeline = KPipeline(lang_code='a')
            except Exception as e:
                print(f"Kokoro pipeline init error: {e}")
                _kokoro_pipeline = None
        return _kokoro_pipeline


def kokoro_available() -> bool:
    """Check if Kokoro TTS backend is available."""
    return _KOKORO_AVAILABLE and _get_kokoro_pipeline() is not None


def list_kokoro_voices() -> dict[str, str]:
    """List available Kokoro voices with display names."""
    if not kokoro_available():
        return {}
    return {f"kokoro-{v}": f"Kokoro {v.replace('-', ' ').title()}" for v in _KOKORO_VOICES}


def synthesize_kokoro(text: str, voice_name: str, length_scale: float = 1.0) -> bytes:
    """Generate speech using Kokoro TTS backend."""
    pipeline = _get_kokoro_pipeline()
    if pipeline is None:
        raise ValueError("Kokoro TTS backend is not available")
    
    voice_id = voice_name.replace("kokoro-", "")
    if voice_id not in _KOKORO_VOICES:
        raise ValueError(f"Unknown Kokoro voice: {voice_name}")
    
    buf = io.BytesIO()
    try:
        stream = pipeline(text, voice=voice_id)
        for piece in stream:
            buf.write(piece.tobytes())
    except Exception as e:
        raise ValueError(f"Kokoro synthesis error: {e}")
    
    return buf.getvalue()
