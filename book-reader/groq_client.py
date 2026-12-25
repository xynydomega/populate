"""Groq API client for AI cleanup and chat endpoints."""

import os
from groq import Groq, APIError, APITimeoutError, RateLimitError


class GroqClient:
    def __init__(self):
        api_key = os.environ.get("GROQ_API_KEY")
        if not api_key:
            raise ValueError("GROQ_API_KEY environment variable not set.\n"
                           "Set it before running: GROQ_API_KEY=your_key python script.py")
        self.client = Groq(api_key=api_key)
        self.default_model = "openai/gpt-oss-20b"

    def enhance(self, text: str, system_prompt: str = "Your role is to clean and improve chapter text."): # type: ignore
        """Call Groq to enhance text and return cleaned version."""
        try:
            completion = self.client.chat.completions.create(
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": text}
                ],
                model=self.default_model,
                timeout=90,
                temperature=0.3
            )
            return completion.choices[0].message.content or ""
        except APIError as e:
            raise RuntimeError(f"Groq API error: {e}")
        except APITimeoutError as e:
            raise RuntimeError(f"Groq request timed out: {e}")
        except RateLimitError as e:
            raise RuntimeError(f"Groq rate limit hit: {e}")
        except Exception as e:
            raise RuntimeError(f"Unexpected Groq error: {e}")


# Public singleton (initialized in module scope with error handling)
# Note: import will raise immediately if GROQ_API_KEY is missing, helping debugging.
client = GroqClient()
