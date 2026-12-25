"""HTTP client for external calls (Groq, Kokoro, etc.)."""

import os
from typing import Dict, Any


def call_groq(message: str, context: str = "", model: str = "openai/gpt-oss-20b") -> Dict[str, Any]:
    """Call Groq and return reply + metadata (date, tokens, etc.)."""
    from groq_client import client
    from datetime import datetime
    now = datetime.now().isoformat()

    full_prompt = f"Context:\n{context}\n\nUser question:\n{message}"
    cleaned = client.enhance(full_prompt)

    return {
        "reply": cleaned,
        "date": now,
        "tokens": len(cleaned)
    }
