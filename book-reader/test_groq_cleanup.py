"""P0 Groq cleanup tests: API client, cleanup endpoint, error cases."""

import os
import sys
from pathlib import Path

book_root = Path(__file__).parent / "data"
book_root.mkdir(exist_ok=True)  # No database initialization required


def test_groq_client_available():
    """Groq client class is importable and can instantiate."""
    from groq_client import client
    assert client is not None


def test_groq_enhance_returns_text():
    """Groq enhance returns non-empty string for a test chunk."""
    from groq_client import client
    text = "Test: The quick brown fox jumps over the lazy dog."
    cleaned = client.enhance(text)
    assert isinstance(cleaned, str)
    assert len(cleaned) > 0
    print("Groq enhance works")


def test_cleanup_available_and_model():
    """cleanup.available() checks GROQ_API_KEY, model_id returns Groq model."""
    import cleanup
    assert cleanup.available() is True
    assert cleanup.model_id() is not None
    assert "gpt" in cleanup.model_id() or "qwen" in cleanup.model_id()


def test_cleanup_missing_api_key():
    """cleanup.available() returns False when GROQ_API_KEY is missing."""
    import cleanup
    original_key = os.environ.get("GROQ_API_KEY")
    os.environ["GROQ_API_KEY"] = ""
    try:
        assert cleanup.available() is False
    finally:
        if original_key:
            os.environ["GROQ_API_KEY"] = original_key


if __name__ == "__main__":
    print("Running Groq cleanup tests...")
    test_groq_client_available()
    test_groq_enhance_returns_text()
    test_cleanup_available_and_model()
    test_cleanup_missing_api_key()
    print("\nAll Groq cleanup tests passed")
