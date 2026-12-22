"""Page region detection for PDFs (DocLayNet classes, YOLOv8n, Apache-2.0).

Renders each page, runs the ONNX detector, and reports which region class
each text line belongs to. Used by parsers._parse_pdf to strip running
headers/footers and to harvest heading candidates.

Graceful degradation: if the model file is missing, onnxruntime is not
installed, or BOOK_READER_LAYOUT=0, available() is False and the parser
falls back to the plain-text pipeline (behaviour identical to pre-B1e).
"""

from __future__ import annotations

import os
from pathlib import Path

import numpy as np

MODEL_PATH = Path(__file__).resolve().parent / "models" / "doclayout_yolov8n.onnx"
INPUT_SIZE = 640
PAD = 114
CONF = 0.35
RENDER_DPI = 150

CLASSES = (
    "Caption", "Footnote", "Formula", "List-item", "Page-footer",
    "Page-header", "Picture", "Section-header", "Table", "Text", "Title",
)
JUNK_REGIONS = frozenset({"Page-header", "Page-footer"})
HEADING_REGIONS = frozenset({"Title", "Section-header"})

_session = None
_state = "unknown"  # unknown | ok | off | error


def _enabled() -> bool:
    return os.environ.get("BOOK_READER_LAYOUT", "").strip().lower() not in {
        "0", "off", "false", "no",
    }


def available() -> bool:
    """True when the detector can run (lazy-loads the session once)."""
    global _session, _state
    if _state == "ok":
        return True
    if _state in ("off", "error"):
        return False
    if not _enabled():
        _state = "off"
        return False
    if not MODEL_PATH.exists():
        _state = "error"
        return False
    try:
        import onnxruntime as ort

        so = ort.SessionOptions()
        so.graph_optimization_level = ort.GraphOptimizationLevel.ORT_ENABLE_ALL
        so.inter_op_num_threads = 1
        threads = os.environ.get("BOOK_READER_LAYOUT_THREADS", "").strip()
        if threads.isdigit() and int(threads) > 0:
            so.intra_op_num_threads = int(threads)
        so.log_severity_level = 3
        _session = ort.InferenceSession(
            str(MODEL_PATH), so, providers=["CPUExecutionProvider"]
        )
        _state = "ok"
    except Exception:
        _session = None
        _state = "error"
    return False if _state == "error" else _state == "ok"


def reset() -> None:
    """Testing hook: forget session/state so the next call re-probes."""
    global _session, _state
    _session = None
    _state = "unknown"


def _letterbox(rgb: np.ndarray) -> tuple[np.ndarray, float, int, int]:
    """Pad/resize HxWx3 RGB to INPUT_SIZE square. Returns canvas, scale, left, top."""
    import cv2

    h, w = rgb.shape[:2]
    scale = min(INPUT_SIZE / h, INPUT_SIZE / w)
    nh, nw = int(round(h * scale)), int(round(w * scale))
    resized = cv2.resize(rgb, (nw, nh), interpolation=cv2.INTER_LINEAR)
    canvas = np.full((INPUT_SIZE, INPUT_SIZE, 3), PAD, dtype=np.uint8)
    top = (INPUT_SIZE - nh) // 2
    left = (INPUT_SIZE - nw) // 2
    canvas[top:top + nh, left:left + nw] = resized
    return canvas, scale, left, top


def detect(rgb: np.ndarray, conf: float = CONF) -> list[dict]:
    """Detect layout regions on an HxWx3 RGB uint8 image.

    Returns boxes in the *original image pixel* coordinate space:
    [{"cls", "score", "x1", "y1", "x2", "y2"}, ...] sorted by reading order
    (top-to-bottom, then left-to-right).
    """
    if not available() or rgb is None or rgb.size == 0:
        return []
    canvas, scale, left, top = _letterbox(rgb)
    x = canvas.astype(np.float32).transpose(2, 0, 1)[None] * (1.0 / 255.0)
    out = _session.run(None, {"images": x})[0][0]
    dets: list[dict] = []
    for row in out:
        score = float(row[4])
        if score < conf:
            continue
        cls = CLASSES[int(row[5])] if 0 <= int(row[5]) < len(CLASSES) else None
        if cls is None:
            continue
        dets.append(
            {
                "cls": cls,
                "score": score,
                "x1": (float(row[0]) - left) / scale,
                "y1": (float(row[1]) - top) / scale,
                "x2": (float(row[2]) - left) / scale,
                "y2": (float(row[3]) - top) / scale,
            }
        )
    dets.sort(key=lambda d: (d["y1"], d["x1"]))
    return dets


def render_rgb(page, dpi: int = RENDER_DPI) -> np.ndarray | None:
    """Render a pymupdf page to HxWx3 RGB uint8, or None if empty."""
    pix = page.get_pixmap(dpi=dpi)
    if pix.width <= 0 or pix.height <= 0:
        return None
    arr = np.frombuffer(pix.samples, dtype=np.uint8)
    arr = arr.reshape(pix.height, pix.width, pix.n)
    if pix.n == 3:
        return arr.copy()
    if pix.n == 4:
        return arr[:, :, :3].copy()
    return np.stack([arr[:, :, 0]] * 3, axis=2).copy()


def region_for_bbox(bbox: tuple[float, float, float, float], regions: list[dict]) -> str | None:
    """Smallest region containing the bbox centre, else None.

    bbox is (x0, y0, x1, y1) in the same pixel space as `regions`.
    """
    if not regions:
        return None
    cx = (bbox[0] + bbox[2]) / 2.0
    cy = (bbox[1] + bbox[3]) / 2.0
    best_cls: str | None = None
    best_area = float("inf")
    for r in regions:
        if r["x1"] <= cx <= r["x2"] and r["y1"] <= cy <= r["y2"]:
            area = (r["x2"] - r["x1"]) * (r["y2"] - r["y1"])
            if area < best_area:
                best_area = area
                best_cls = r["cls"]
    return best_cls
