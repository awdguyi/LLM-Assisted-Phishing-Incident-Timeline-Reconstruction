"""Dataset loading utilities for the Week 14 phishing email prototype."""

from __future__ import annotations

from pathlib import Path
from typing import Iterable

import pandas as pd
from datasets import load_dataset


PROJECT_ROOT = Path(__file__).resolve().parents[1]
RAW_DATA_DIR = PROJECT_ROOT / "data" / "raw"
TEXT_COLUMN_CANDIDATES = [
    "email_text",
    "Email Text",
    "text",
    "body",
    "email",
    "Email",
    "message",
    "Message",
]
LABEL_COLUMN_CANDIDATES = [
    "label",
    "Email Type",
    "email_type",
    "type",
    "class",
    "Category",
    "category",
]


def _normalize_column_name(name: str) -> str:
    return "".join(char.lower() for char in name if char.isalnum())


def _find_column(columns: Iterable[str], candidates: Iterable[str]) -> str | None:
    """Find a column using exact and normalized candidate matching."""
    columns_list = list(columns)
    normalized_lookup = {_normalize_column_name(column): column for column in columns_list}

    for candidate in candidates:
        if candidate in columns_list:
            return candidate

    for candidate in candidates:
        normalized = _normalize_column_name(candidate)
        if normalized in normalized_lookup:
            return normalized_lookup[normalized]

    return None


def _normalize_label(value: object) -> str | None:
    """Normalize common phishing dataset labels to phishing or legitimate."""
    if pd.isna(value):
        return None

    text = str(value).strip().lower()
    if not text:
        return None

    phishing_values = {
        "phishing",
        "phishing email",
        "malicious",
        "spam",
        "1",
        "true",
        "yes",
    }
    legitimate_values = {
        "legitimate",
        "legit",
        "safe",
        "safe email",
        "ham",
        "benign",
        "0",
        "false",
        "no",
    }

    if text in phishing_values or "phishing" in text:
        return "phishing"
    if text in legitimate_values or "safe" in text or "legitimate" in text:
        return "legitimate"
    return None


def _standardize_dataframe(df: pd.DataFrame) -> pd.DataFrame:
    """Convert a source dataframe into email_id, email_text, and label columns."""
    if df.empty:
        raise ValueError("Loaded dataset is empty.")

    text_column = _find_column(df.columns, TEXT_COLUMN_CANDIDATES)
    label_column = _find_column(df.columns, LABEL_COLUMN_CANDIDATES)

    if text_column is None:
        raise ValueError(
            "Could not detect an email text column. "
            f"Available columns: {list(df.columns)}"
        )
    if label_column is None:
        raise ValueError(
            "Could not detect a label column. "
            f"Available columns: {list(df.columns)}"
        )

    standardized = pd.DataFrame(
        {
            "email_id": range(1, len(df) + 1),
            "email_text": df[text_column].astype("string"),
            "label": df[label_column].map(_normalize_label),
        }
    )
    standardized["email_text"] = standardized["email_text"].fillna("").str.strip()
    standardized = standardized.dropna(subset=["label"])
    standardized = standardized[standardized["email_text"].str.len() >= 20]
    standardized = standardized.reset_index(drop=True)
    standardized["email_id"] = range(1, len(standardized) + 1)

    if standardized.empty:
        raise ValueError("No usable rows remained after cleaning text and labels.")

    return standardized


def _load_local_csv() -> pd.DataFrame | None:
    """Load the first available local CSV from data/raw, if one exists."""
    csv_files = sorted(RAW_DATA_DIR.glob("*.csv"))
    if not csv_files:
        return None

    errors: list[str] = []
    for csv_file in csv_files:
        try:
            df = pd.read_csv(csv_file)
            return _standardize_dataframe(df)
        except Exception as exc:  # noqa: BLE001 - include source-specific detail.
            errors.append(f"{csv_file.name}: {exc}")

    raise RuntimeError(
        "Found local CSV files, but none could be loaded successfully:\n"
        + "\n".join(errors)
    )


def _load_hugging_face_dataset() -> pd.DataFrame:
    """Load the main phishing email dataset from Hugging Face."""
    dataset = load_dataset("zefang-liu/phishing-email-dataset")
    split_name = "train" if "train" in dataset else next(iter(dataset.keys()))
    df = dataset[split_name].to_pandas()
    return _standardize_dataframe(df)


def load_email_dataset(source: str = "auto") -> pd.DataFrame:
    """Load phishing email data from local CSV or Hugging Face.

    Args:
        source: One of `auto`, `local`, or `huggingface`.

    Returns:
        A dataframe with `email_id`, `email_text`, and `label`.

    Raises:
        RuntimeError: If the requested source cannot be loaded.
        ValueError: If source is unsupported.
    """
    source = source.lower().strip()
    if source not in {"auto", "local", "huggingface", "hf"}:
        raise ValueError("source must be one of: auto, local, huggingface")

    if source in {"auto", "local"}:
        local_df = _load_local_csv()
        if local_df is not None:
            return local_df
        if source == "local":
            raise RuntimeError(f"No CSV files found in {RAW_DATA_DIR}.")

    try:
        return _load_hugging_face_dataset()
    except Exception as exc:  # noqa: BLE001 - convert to clear user-facing error.
        raise RuntimeError(
            "Unable to load dataset. Add a CSV file to data/raw/ or ensure Hugging "
            "Face dataset access is available for zefang-liu/phishing-email-dataset. "
            f"Original error: {exc}"
        ) from exc
