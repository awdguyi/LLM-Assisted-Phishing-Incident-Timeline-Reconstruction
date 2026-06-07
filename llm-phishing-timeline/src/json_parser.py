"""JSON parsing and repair logic for LLM responses."""

from __future__ import annotations

import json
import re

FALLBACK_RESULT: dict[str, object] = {
    "classification": "unknown",
    "risk_score": 0,
    "attack_intent": "unknown",
    "attack_timeline": [],
    "key_indicators": [],
    "recommended_actions": [],
    "short_explanation": "JSON parsing failed",
    "parse_error": True,
}


def parse_llm_json(response_text: str) -> dict[str, object]:
    """Parse JSON from an LLM response with fallback repair strategies.

    Tries three strategies in order:
    1. Direct JSON parse of the full response.
    2. Extract JSON from a markdown code block.
    3. Extract the first {...} object using regex.
    Returns a fallback dict if all strategies fail.
    """
    text = response_text.strip()

    try:
        return json.loads(text)
    except json.JSONDecodeError:
        pass

    match = re.search(r"```(?:json)?\s*(\{.*?\})\s*```", text, re.DOTALL)
    if match:
        try:
            return json.loads(match.group(1))
        except json.JSONDecodeError:
            pass

    match = re.search(r"\{.*\}", text, re.DOTALL)
    if match:
        try:
            return json.loads(match.group(0))
        except json.JSONDecodeError:
            pass

    return dict(FALLBACK_RESULT)


def extract_classification(parsed: dict[str, object]) -> str:
    """Normalize the classification field to 'phishing', 'legitimate', or 'unknown'."""
    raw = str(parsed.get("classification", "")).lower().strip()
    if "phishing" in raw:
        return "phishing"
    if "legitimate" in raw or "benign" in raw or "safe" in raw:
        return "legitimate"
    return "unknown"
