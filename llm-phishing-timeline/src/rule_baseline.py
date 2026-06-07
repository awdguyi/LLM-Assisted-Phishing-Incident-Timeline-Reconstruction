"""Rule-based phishing baseline detector for Week 14."""

from __future__ import annotations

import re

import pandas as pd


PHISHING_KEYWORDS = [
    "urgent",
    "verify",
    "password",
    "account suspended",
    "click here",
    "login",
    "bank",
    "invoice",
    "payment",
    "wire transfer",
    "update your account",
    "confirm your identity",
    "security alert",
    "unusual activity",
    "limited time",
    "immediate action",
    "credentials",
    "reset your password",
]


def predict_rule_based(email_text: str) -> dict[str, object]:
    """Predict phishing risk using keyword matching."""
    normalized_text = str(email_text).lower()
    matched_keywords = [
        keyword
        for keyword in PHISHING_KEYWORDS
        if re.search(rf"\b{re.escape(keyword)}\b", normalized_text)
    ]
    baseline_score = min(len(matched_keywords) * 10, 100)
    prediction = "phishing" if baseline_score >= 20 else "legitimate"

    return {
        "baseline_prediction": prediction,
        "baseline_score": baseline_score,
        "matched_keywords": "; ".join(matched_keywords),
    }


def run_baseline(df: pd.DataFrame) -> pd.DataFrame:
    """Run the rule-based baseline on a dataframe of emails."""
    required_columns = {"email_id", "email_text", "label"}
    missing = required_columns.difference(df.columns)
    if missing:
        raise ValueError(f"Missing required columns for baseline: {sorted(missing)}")

    records: list[dict[str, object]] = []
    for row in df.itertuples(index=False):
        result = predict_rule_based(row.email_text)
        records.append(
            {
                "email_id": row.email_id,
                "email_text": row.email_text,
                "true_label": row.label,
                **result,
            }
        )

    return pd.DataFrame(records)
