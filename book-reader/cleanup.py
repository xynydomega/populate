import os

from groq_client import client

_SYSTEM_PROMPT = (
    "You prepare book text for a text-to-speech engine. Rewrite the passage so it sounds "
    "natural when read aloud: spell out symbols and units (e.g. $5 becomes five dollars, "
    "10%% becomes ten percent, 2024 can stay), expand spoken abbreviations (Dr. becomes Doctor, "
    "Mr. becomes Mister, e.g. becomes for example), fix hyphenated line-break artifacts, and keep "
    "paragraph breaks. Do not add, remove, or editorialize any content. "
    "Output only the rewritten text with no commentary."
)


def available() -> bool:
    return bool(os.environ.get("GROQ_API_KEY"))


def model_id() -> str | None:
    return "openai/gpt-oss-20b"


def split_chunks(text: str) -> list[str]:
    return _chunk_for_llm(text, 2500)


def enhance_chunk(chunk: str) -> str:
    return client.enhance(chunk, system_prompt=_SYSTEM_PROMPT)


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
    return client.enhance(message, system_prompt=_CHAT_SYSTEM_PROMPT)


_TALK_SYSTEM_PROMPT = (
    "You are Qwen, a helpful assistant inside the Populate study app. Answer clearly and briefly "
    "in plain text. If you do not know something, say so."
)


def converse(messages: list[dict]) -> str:
    # Combine all user messages into a single prompt
    user_parts = []
    for m in messages:
        role = m.get("role", "user")
        content = m.get("content") or m.get("text") or str(m)
        if role == "user":
            user_parts.append(str(content))
        elif role == "assistant" and user_parts:
            user_parts.append(f"Assistant said: {content}")
    combined = "\n\n".join(user_parts)
    return client.enhance(combined, system_prompt=_TALK_SYSTEM_PROMPT)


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
