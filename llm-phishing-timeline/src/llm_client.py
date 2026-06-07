"""Claude API client for phishing email analysis."""

from __future__ import annotations

import os
import time
from pathlib import Path

import anthropic
from dotenv import load_dotenv

from src.llm_prompt import build_analysis_prompt

load_dotenv(Path(__file__).resolve().parents[1] / ".env")

DEFAULT_MODEL = "claude-haiku-4-5-20251001"
MAX_TOKENS = 1024
RETRY_DELAY = 2.0


def _get_client() -> anthropic.Anthropic:
    api_key = os.environ.get("ANTHROPIC_API_KEY", "")
    if not api_key:
        raise ValueError("ANTHROPIC_API_KEY not found. Check your .env file.")
    return anthropic.Anthropic(api_key=api_key)


def analyze_email_with_llm(
    email_text: str,
    model: str = DEFAULT_MODEL,
    retries: int = 2,
) -> str:
    """Send one email to the Claude API and return the raw response text."""
    client = _get_client()
    prompt = build_analysis_prompt(email_text)

    for attempt in range(retries + 1):
        try:
            message = client.messages.create(
                model=model,
                max_tokens=MAX_TOKENS,
                messages=[{"role": "user", "content": prompt}],
            )
            return message.content[0].text
        except anthropic.RateLimitError:
            if attempt < retries:
                time.sleep(RETRY_DELAY * (attempt + 1))
            else:
                raise
        except anthropic.APIError as exc:
            if attempt < retries:
                time.sleep(RETRY_DELAY)
            else:
                raise RuntimeError(f"API error after {retries + 1} attempts: {exc}") from exc

    return ""
