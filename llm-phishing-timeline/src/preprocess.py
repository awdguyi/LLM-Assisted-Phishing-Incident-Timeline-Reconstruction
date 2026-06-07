"""Preprocessing helpers for phishing email text."""

from __future__ import annotations

import re
from pathlib import Path

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[1]
PROCESSED_DATA_DIR = PROJECT_ROOT / "data" / "processed"


def clean_email_text(text: str) -> str:
    """Clean email text while keeping basic punctuation and readable content."""
    if text is None:
        return ""

    cleaned = str(text)
    cleaned = re.sub(r"\s+", " ", cleaned)
    cleaned = re.sub(r"([!?.\-_=*#])\1{3,}", r"\1\1\1", cleaned)
    cleaned = cleaned.strip()
    return cleaned


def create_sample_dataset(df: pd.DataFrame, sample_size: int = 500) -> pd.DataFrame:
    """Create a cleaned, approximately balanced sample dataset."""
    required_columns = {"email_id", "email_text", "label"}
    missing = required_columns.difference(df.columns)
    if missing:
        raise ValueError(f"Missing required columns for preprocessing: {sorted(missing)}")

    cleaned = df.copy()
    cleaned["email_text"] = cleaned["email_text"].map(clean_email_text)
    cleaned = cleaned[cleaned["email_text"].str.len() >= 20]
    cleaned = cleaned[cleaned["label"].isin(["phishing", "legitimate"])]
    cleaned = cleaned.reset_index(drop=True)

    if cleaned.empty:
        raise ValueError("No rows available after preprocessing.")

    target_size = min(sample_size, len(cleaned))
    labels = ["phishing", "legitimate"]
    per_label = target_size // 2
    samples: list[pd.DataFrame] = []

    for label in labels:
        subset = cleaned[cleaned["label"] == label]
        if not subset.empty:
            samples.append(subset.sample(n=min(per_label, len(subset)), random_state=42))

    sampled = pd.concat(samples) if samples else pd.DataFrame(columns=cleaned.columns)
    remaining_slots = target_size - len(sampled)
    if remaining_slots > 0:
        remaining = cleaned.drop(index=sampled.index, errors="ignore")
        if not remaining.empty:
            sampled = pd.concat(
                [
                    sampled,
                    remaining.sample(
                        n=min(remaining_slots, len(remaining)),
                        random_state=42,
                    ),
                ]
            )

    sampled = sampled.sample(frac=1, random_state=42).reset_index(drop=True)
    sampled["email_id"] = range(1, len(sampled) + 1)

    PROCESSED_DATA_DIR.mkdir(parents=True, exist_ok=True)
    sampled.to_csv(PROCESSED_DATA_DIR / "sampled_emails.csv", index=False)
    return sampled
