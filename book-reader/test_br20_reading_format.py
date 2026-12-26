"""BR20: headings, lists and paragraphs survive PDF parsing; sentence numbers match blocks; the chapter API returns blocks."""

import tempfile
from pathlib import Path

import fitz

import blocks
import tts


def main():
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "b.pdf"
        doc = fitz.open()
        page = doc.new_page()
        page.insert_text((72, 120), "3.1 Heat Capacity", fontsize=18)
        for i, line in enumerate(["Heat capacity is the heat needed to raise the",
                                  "temperature of a body by one kelvin.",
                                  "(i) solids", "(ii) liquids"]):
            page.insert_text((72, 150 + i * 14 + (10 if i > 1 else 0)), line, fontsize=11)
        page.insert_text((300, 820), "12", fontsize=10)
        doc.save(path)
        doc.close()

        chapter = {"title": "3.1 Heat Capacity", "page_start": 1,
                   "text": "3.1 Heat Capacity Heat capacity is the heat needed to raise the temperature of a "
                           "body by one kelvin. (i) solids (ii) liquids"}
        assert blocks.apply(path, [chapter]) == 1
        found = chapter["blocks"]
        assert [b["kind"] for b in found] == ["heading", "paragraph", "list", "list"], found
        assert found[1]["text"].endswith("raise the temperature of a body by one kelvin.")
        assert "12" not in [b["text"] for b in found]  # page number dropped

        sentences = [s for seg in chapter["segments"] for s in tts.split_sentences(seg["text"])]
        assert sum(b["count"] for b in found) == len(sentences)
        assert sentences[found[2]["start"]] == "(i) solids"

        lossy = {"title": "x", "page_start": 1, "text": "word " * 500}
        assert blocks.apply(path, [lossy]) == 0 and "blocks" not in lossy

        # --- fix: lone markers and two-line contents fold together ---
        # (real PDFs extract '●' / '17.' and the contents page number as their own
        # lines at the same y as the text; bullet-leader contents lines too)
        assert blocks._CONTENTS.search("Course Overview••••••••..")
        doc2 = fitz.open()
        for pno in range(3):
            pg = doc2.new_page()
            pg.insert_text((72, 30), "MY HEADER", fontsize=10)
            pg.insert_text((72, 140), "Body line here for context.", fontsize=13)
        pg = doc2[0]
        pg.insert_text((72, 190), "●", fontsize=13)
        pg.insert_text((110, 190), "Alpha item text here.", fontsize=13)
        pg.insert_text((72, 230), "17.", fontsize=13)
        pg.insert_text((110, 230), "Numbered item text.", fontsize=13)
        pg.insert_text((72, 270), "Introduction....................", fontsize=13)
        pg.insert_text((400, 270), "iv", fontsize=13)
        pg.insert_text((72, 300), "Summary...........................", fontsize=13)
        pg.insert_text((400, 300), "xv", fontsize=13)
        with doc2:
            found2 = blocks.pdf_blocks(doc2)
        list_texts = [b["text"] for b in found2 if b["kind"] == "list"]
        assert any(t.endswith("Alpha item text here.") for t in list_texts), list_texts
        assert any(t.startswith("17.") and t.endswith("Numbered item text.") for t in list_texts), list_texts
        assert "Introduction — p. iv" in list_texts, list_texts
        assert "Summary — p. xv" in list_texts, list_texts
        assert not any(b["text"] == "MY HEADER" for b in found2), [b["text"] for b in found2]
        para_texts = [b["text"] for b in found2 if b["kind"] == "paragraph"]
        assert any(len(t.split()) >= 4 for t in para_texts), para_texts  # sentences stay joined

        # --- API level: the chapter response carries blocks (phase 2) ---
        from fastapi.testclient import TestClient

        import app as appmod
        from testutil import upload_book

        with TestClient(appmod.app) as client:
            book = upload_book(client, "b.pdf", path.read_bytes(), "application/pdf")
            r = client.get(f"/api/books/{book['id']}/chapters/0")
            r.raise_for_status()
            ch = r.json()
            assert ch["blocks"], ch
            assert [b["kind"] for b in ch["blocks"]] == ["heading", "paragraph", "list", "list"], ch["blocks"]
            assert sum(b["count"] for b in ch["blocks"]) == len(ch["sentences"]), ch
            pos = 0
            for b in ch["blocks"]:
                assert b["start"] == pos, ch["blocks"]
                pos += b["count"]
            assert ch["sentences"][ch["blocks"][2]["start"]] == "(i) solids", ch["sentences"]
            client.delete(f"/api/books/{book['id']}")

    print("BR20 READING FORMAT TESTS PASSED")


if __name__ == "__main__":
    main()
