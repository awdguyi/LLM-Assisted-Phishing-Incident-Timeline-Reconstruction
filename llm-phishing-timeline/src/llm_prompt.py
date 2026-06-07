"""LLM prompt template generation for phishing email analysis."""

from __future__ import annotations


def build_analysis_prompt(email_text: str) -> str:
    """Build a structured analysis prompt without calling any LLM API."""
    return f"""You are a cybersecurity analyst.

Analyze the email and return structured JSON.

Return only valid JSON using this schema:

{{
  "classification": "phishing or legitimate",
  "risk_score": 0-100,
  "attack_intent": "credential theft / invoice fraud / account takeover / malware delivery / benign / unknown",
  "attack_timeline": [
    {{
      "stage": "lure / urgency pressure / credential request / malicious action / benign communication",
      "evidence": "quote or summarize evidence from email"
    }}
  ],
  "key_indicators": [
    "indicator 1",
    "indicator 2"
  ],
  "recommended_actions": [
    "action 1",
    "action 2"
  ],
  "short_explanation": "brief explanation"
}}

Email to analyze:
\"\"\"
{email_text}
\"\"\"
"""
