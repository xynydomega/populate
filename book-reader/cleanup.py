import os

import httpx

LLAMA_URL = os.environ.get("LLAMA_URL", "http://localhost:8080/v1")

_SYSTEM_PROMPT = (
    "You prepare book text for a text-to-speech engine. Rewrite the passage so it sounds "
    "natural when read aloud: spell out symbols and units (e.g. $5 becomes five dollars, "
    "10%% becomes ten percent, 2024 can stay), expand spoken abbreviations (Dr. becomes Doctor, "
    "Mr. becomes Mister, e.g. becomes for example), fix hyphenated line-break artifacts, and keep "
    "paragraph breaks. Do not add, remove, or editorialize any content. "
    "Output only the rewritten text with no commentary."
)


def _client() -> httpx.Client:
    return httpx.Client(base_url=LLAMA_URL, timeout=httpx.Timeout(300.0, connect=3.0))


def available() -> bool:
    try:
        with _client() as client:
            r = client.get("/models")
            return r.status_code == 200 and bool(r.json().get("data"))
    except httpx.HTTPError:
        return False


def model_id() -> str | None:
    try:
        with _client() as client:
            r = client.get("/models")
            r.raise_for_status()
            models = [m.get("id", "") for m in r.json().get("data", [])]
    except httpx.HTTPError:
        return None
    if not models:
        return None
    pick = models[0]
    for m in models:
        if "qwen" in m.lower():
            pick = m
            break
    if "\\" in pick or "/" in pick:
        pick = os.path.splitext(os.path.basename(pick))[0]
    return pick


def split_chunks(text: str) -> list[str]:
    return _chunk_for_llm(text, 2500)


def enhance_chunk(chunk: str) -> str:
    model = model_id()
    if not model:
        raise RuntimeError("No local model available")
    with _client() as client:
        r = client.post(
            "/chat/completions",
            json={
                "model": model,
                "messages": [
                    {"role": "system", "content": _SYSTEM_PROMPT},
                    {"role": "user", "content": chunk},
                ],
                "temperature": 0.2,
            },
        )
        r.raise_for_status()
        return r.json()["choices"][0]["message"]["content"].strip()


def enhance_text(text: str) -> str:
    return "\n\n".join(enhance_chunk(chunk) for chunk in split_chunks(text))


_CHAT_SYSTEM_PROMPT = (
    "You are the assistant inside Populate's mental map. Reply in plain text only "
    "(no markdown, no bold, no lists, no numbering, no quotes around the reply). "
    "Stay under 60 words: 2-4 short sentences, friendly and direct, suitable to be "
    "read aloud by a TTS voice. Never stop mid-thought — always finish the sentence "
    "you are on, even if you must cut the answer short."
)


def chat(message: str) -> str:
    model = model_id()
    if not model:
        raise RuntimeError("No local model available")
    with _client() as client:
        r = client.post(
            "/chat/completions",
            json={
                "model": model,
                "messages": [
                    {"role": "system", "content": _CHAT_SYSTEM_PROMPT},
                    {"role": "user", "content": message},
                ],
                "temperature": 0.3,
                "max_tokens": 300,
            },
        )
        r.raise_for_status()
        return r.json()["choices"][0]["message"]["content"].strip()


def _chunk_for_llm(text: str, max_chars: int) -> list[str]:
    paragraphs = text.split("\n\n")
    chunks: list[str] = []
    current = ""
    for para in paragraphs:
        candidate = f"{current}\n\n{para}" if current else para
        if len(candidate) > max_chars and current:
            chunks.append(current)
            current = para
        else:
            current = candidate
    if current:
        chunks.append(current)
    return chunks or [text[:max_chars]]
