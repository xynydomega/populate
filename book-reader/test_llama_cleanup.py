"""L1 local LLM: llama.cpp endpoint, qwen preference, enhance guard."""

import os
import sys
import time
from unittest import mock

import cleanup
from fastapi.testclient import TestClient


def test_default_url_is_llama():
    assert cleanup.LLAMA_URL == "http://localhost:8080/v1"
    assert "1234" not in cleanup.LLAMA_URL


def test_model_prefers_qwen():
    models = [
        {"id": "gemma-4-e2b"},
        {"id": "Qwen2.5-Coder-1.5B-Instruct-GGUF-Q4_K_M"},
    ]
    with mock.patch.object(cleanup, "_client") as c:
        c.return_value.__enter__.return_value.get.return_value = mock.Mock(
            status_code=200, json=lambda: {"data": models}, raise_for_status=lambda: None
        )
        assert cleanup.model_id() == "Qwen2.5-Coder-1.5B-Instruct-GGUF-Q4_K_M"


def test_model_falls_back_to_first():
    models = [{"id": "some-other-model"}]
    with mock.patch.object(cleanup, "_client") as c:
        c.return_value.__enter__.return_value.get.return_value = mock.Mock(
            status_code=200, json=lambda: {"data": models}, raise_for_status=lambda: None
        )
        assert cleanup.model_id() == "some-other-model"


def test_model_id_shortens_file_paths():
    models = [
        {"id": r"C:\models\qwen\qwen2.5-coder-1.5b-instruct-q4_k_m.gguf"},
    ]
    with mock.patch.object(cleanup, "_client") as c:
        c.return_value.__enter__.return_value.get.return_value = mock.Mock(
            status_code=200, json=lambda: {"data": models}, raise_for_status=lambda: None
        )
        assert cleanup.model_id() == "qwen2.5-coder-1.5b-instruct-q4_k_m"


def test_available_false_when_down():
    with mock.patch.object(cleanup, "_client") as c:
        c.return_value.__enter__.return_value.get.side_effect = cleanup.httpx.HTTPError("down")
        assert cleanup.available() is False


def test_chunking_keeps_text():
    text = "\n\n".join(f"Paragraph {i}." for i in range(50))
    chunks = cleanup._chunk_for_llm(text, 3500)
    assert chunks
    assert all(len(c) <= 4000 for c in chunks)


def test_status_and_enhance_without_server():
    import app as app_mod

    client = TestClient(app_mod.app)
    r = client.get("/api/status")
    assert r.status_code == 200
    body = r.json()
    assert "llm" in body and "llm_model" in body
    assert "gemma" not in body
    assert body["llm"] is False or isinstance(body["llm"], bool)


def test_enhance_job_flow():
    import app as app_mod
    from testutil import upload_book

    with TestClient(app_mod.app) as client:
        book = upload_book(
            client, "enhance_flow.txt", b"Para one.\n\nPara two.\n\nPara three."
        )
        bid = book["id"]
        with mock.patch.object(cleanup, "available", return_value=True), \
             mock.patch.object(cleanup, "split_chunks", return_value=["c1", "c2", "c3"]), \
             mock.patch.object(
                 cleanup,
                 "enhance_chunk",
                 side_effect=["cleaned-1", "cleaned-2", "cleaned-3"],
             ):
            r = client.post(f"/api/books/{bid}/chapters/0/enhance")
            assert r.status_code == 202, (r.status_code, r.text[:200])
            body = r.json()
            assert body["state"] == "running", body
            assert body["chunk"] == 0, body
            assert body["total"] == 3, body
            deadline = time.time() + 5
            st = {}
            while time.time() < deadline:
                st = client.get(
                    f"/api/books/{bid}/chapters/0/enhance/status"
                ).json()
                if st.get("state") in ("done", "error"):
                    break
                time.sleep(0.05)
            assert st.get("state") == "done", st
            assert st.get("chunk") == 3, st
            assert st.get("error") is None, st
            ch = client.get(f"/api/books/{bid}/chapters/0").json()
            assert ch["text"] == "cleaned-1\n\ncleaned-2\n\ncleaned-3", ch["text"]
            assert ch["sentences"], ch
        r = client.delete(f"/api/books/{bid}")
        r.raise_for_status()


def test_enhance_503_when_down():
    import app as app_mod
    from testutil import upload_book

    with TestClient(app_mod.app) as client:
        book = upload_book(client, "enhance_down.txt", b"Hello there.")
        bid = book["id"]
        with mock.patch.object(cleanup, "available", return_value=False):
            r = client.post(f"/api/books/{bid}/chapters/0/enhance")
            assert r.status_code == 503, (r.status_code, r.text[:200])
            assert "detail" in r.json(), r.text[:200]
        r = client.delete(f"/api/books/{bid}")
        r.raise_for_status()


if __name__ == "__main__":
    test_default_url_is_llama()
    test_model_prefers_qwen()
    test_model_falls_back_to_first()
    test_model_id_shortens_file_paths()
    test_available_false_when_down()
    test_chunking_keeps_text()
    test_status_and_enhance_without_server()
    test_enhance_job_flow()
    test_enhance_503_when_down()
    print("test_llama_cleanup: OK")
    sys.exit(0)
