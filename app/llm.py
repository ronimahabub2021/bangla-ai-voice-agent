"""Optional LLM reply. Only used when an API key env var is set; rules otherwise.
Never commit keys. Free-tier limits apply — see README voice/LLM table."""
import os
def llm_reply(message: str, language: str) -> str | None:
    key = os.getenv("GEMINI_API_KEY") or os.getenv("OPENAI_API_KEY")
    if not key:
        return None
    # Intentionally not calling any API in demo/tests without explicit owner setup.
    # Wire your provider here with httpx, timeout, and fallback to rules on error.
    return None
