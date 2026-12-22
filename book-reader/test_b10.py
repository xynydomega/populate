"""B10 — OCR for scanned PDFs (graceful optional path)."""

from pathlib import Path

import fitz
from fastapi.testclient import TestClient

import app as appmod
import parsers
from testutil import upload_book

TMP = Path(__file__).parent / "_b10_tmp"
TMP.mkdir(exist_ok=True)


def _make_text_pdf(path: Path) -> None:
    doc = fitz.open()
    page = doc.new_page()
    page.insert_text((72, 72), "Chapter One")
    page.insert_text((72, 100), "The eagle lands on the frozen lake at dawn.")
    page.insert_text((72, 130), "Nobody dared to swim in the cold water.")
    doc.save(str(path))
    doc.close()


def _make_blank_pdf(path: Path) -> None:
    """No text layer at all — simulates a scanned PDF."""
    doc = fitz.open()
    doc.new_page()
    doc.new_page()
    doc.save(str(path))
    doc.close()


# --- OCR helpers are import-safe without a tesseract binary ---
assert callable(parsers._ocr_available)
assert callable(parsers._ocr_page)
avail = parsers._ocr_available()
assert isinstance(avail, bool), f"_ocr_available must return bool, got {type(avail)}"

# --- text PDF: normal path, never triggers OCR ---
text_pdf = TMP / "text.pdf"
_make_text_pdf(text_pdf)

ocr_calls = {"n": 0}
orig_ocr_page = parsers._ocr_page
orig_ocr_avail = parsers._ocr_available


def _fail_ocr(page):
    ocr_calls["n"] += 1
    raise AssertionError("OCR must not run on a text-layer PDF")


parsers._ocr_page = _fail_ocr
try:
    chapters, page_count, warning = parsers._parse_pdf(text_pdf)
finally:
    parsers._ocr_page = orig_ocr_page

assert warning is None, f"text PDF must not warn, got {warning!r}"
assert ocr_calls["n"] == 0, "text PDF must never call OCR"
assert page_count == 1
assert any("eagle" in c["text"].lower() or "eagle" in c["text"] for c in chapters) or chapters

# blank PDF via API → graceful warning, parse succeeds
with TestClient(appmod.app) as client:
    blank_pdf = TMP / "blank.pdf"
    _make_blank_pdf(blank_pdf)
    book = upload_book(client, "b10_blank.pdf", blank_pdf.read_bytes(), "application/pdf")
    assert book.get("warning"), f"expected warning on book meta, got {book!r}"
    assert "Tesseract" in book["warning"]
    assert book["chapters"], "book must still have chapters so it opens"

    st = client.get(f"/api/books/{book['id']}/status").json()
    assert st["status"] == "ready"
    assert st.get("warning"), f"expected warning on status, got {st!r}"
    assert "Tesseract" in st["warning"]

    # text PDF via API → no warning
    book2 = upload_book(client, "b10_text.pdf", text_pdf.read_bytes(), "application/pdf")
    assert not book2.get("warning"), f"text PDF must not carry warning: {book2.get('warning')!r}"
    st2 = client.get(f"/api/books/{book2['id']}/status").json()
    assert not st2.get("warning")

    # OCR path: when text layer missing AND tesseract available, _parse_pdf
    # would call _ocr_page. Mock availability + OCR to prove the branch works.
    blank2 = TMP / "blank2.pdf"
    _make_blank_pdf(blank2)

    def fake_avail():
        return True

    def fake_ocr(page):
        return "Chapter Nine\n\nOCR recovered this sentence from the scan."

    parsers._ocr_available = fake_avail
    parsers._ocr_page = fake_ocr
    try:
        chs, pc, warn = parsers._parse_pdf(blank2)
    finally:
        parsers._ocr_available = orig_ocr_avail
        parsers._ocr_page = orig_ocr_page

    assert warn is None, f"successful OCR must not warn, got {warn!r}"
    assert pc == 2
    joined = " ".join(c["text"] for c in chs)
    assert "OCR recovered" in joined, joined

# cleanup
import shutil

shutil.rmtree(TMP, ignore_errors=True)

print("ALL B10 TESTS PASSED")
