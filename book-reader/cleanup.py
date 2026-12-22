import os

import httpx

LMSTUDIO_URL = os.environ.get("LMSTUDIO_URL", "http://localhost:1234/v1")

_SYSTEM_PROMPT = (
    "You prepare book text for a text-to-speech engine. Rewrite the passage so it sounds "
    "natural when read aloud: spell out symbols and units (e.g. $5 becomes five dollars, "
    "10%% becomes ten percent, 2024 can stay), expand spoken abbreviations (Dr. becomes Doctor, "
    "Mr. becomes Mister, e.g. becomes for example), fix hyphenated line-break artifacts, and keep "
    "paragraph breaks. Do not add, remove, or editorialize any content. "
    "Output only the rewritten text with no commentary."
)


def _client() -> httpx.Client:
    return httpx.Client(base_url=LMSTUDIO_URL, timeout=httpx.Timeout(180.0, connect=3.0))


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
    for m in models:
        if "gemma" in m.lower():
            return m
    return models[0]


def enhance_text(text: str) -> str:
    model = model_id()
    if not model:
        raise RuntimeError("No local model available")
    chunks = _chunk_for_llm(text, 3500)
    out_parts = []
    with _client() as client:
        for chunk in chunks:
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
            out_parts.append(r.json()["choices"][0]["message"]["content"].strip())
    return "\n\n".join(out_parts)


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
