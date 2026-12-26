"""AI17 phase 2: MiniLM sentence embeddings (compact ONNX model, runs on CPU)."""

import urllib.request
from pathlib import Path

import numpy as np

MODEL_DIR = Path(__file__).parent / "models" / "minilm"
_BASE = "https://huggingface.co/Xenova/all-MiniLM-L6-v2/resolve/main/"
_FILES = {"model.onnx": "onnx/model_quantized.onnx", "tokenizer.json": "tokenizer.json"}
_loaded = None


def download() -> None:
    MODEL_DIR.mkdir(parents=True, exist_ok=True)
    for name, remote in _FILES.items():
        target = MODEL_DIR / name
        if not target.exists():
            part = target.with_suffix(".part")
            urllib.request.urlretrieve(_BASE + remote, part)
            part.replace(target)


def _load():
    global _loaded
    if _loaded is None:
        import onnxruntime
        from tokenizers import Tokenizer

        tokenizer = Tokenizer.from_file(str(MODEL_DIR / "tokenizer.json"))
        tokenizer.enable_truncation(max_length=256)
        tokenizer.enable_padding()
        session = onnxruntime.InferenceSession(str(MODEL_DIR / "model.onnx"), providers=["CPUExecutionProvider"])
        _loaded = tokenizer, session
    return _loaded


def embed(texts: list[str], batch: int = 32) -> np.ndarray:
    """One unit-length vector per text."""
    tokenizer, session = _load()
    wanted = {i.name for i in session.get_inputs()}
    out = []
    for start in range(0, len(texts), batch):
        encoded = tokenizer.encode_batch(texts[start:start + batch])
        feed = {
            "input_ids": np.array([e.ids for e in encoded], dtype=np.int64),
            "attention_mask": np.array([e.attention_mask for e in encoded], dtype=np.int64),
            "token_type_ids": np.array([e.type_ids for e in encoded], dtype=np.int64),
        }
        tokens = session.run(None, {k: v for k, v in feed.items() if k in wanted})[0]
        mask = feed["attention_mask"][..., None]
        out.append((tokens * mask).sum(1) / mask.sum(1))
    vectors = np.vstack(out) if out else np.zeros((0, 384))
    return vectors / np.clip(np.linalg.norm(vectors, axis=1, keepdims=True), 1e-9, None)
