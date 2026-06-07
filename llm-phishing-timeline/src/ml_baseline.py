"""TF-IDF + Logistic Regression ML baseline for phishing email classification."""

from __future__ import annotations

import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
)
from sklearn.pipeline import Pipeline


def train_ml_baseline(train_df: pd.DataFrame) -> Pipeline:
    """Train a TF-IDF + Logistic Regression pipeline on labeled email data."""
    pipeline: Pipeline = Pipeline(
        [
            (
                "tfidf",
                TfidfVectorizer(
                    max_features=5000,
                    ngram_range=(1, 2),
                    stop_words="english",
                    sublinear_tf=True,
                ),
            ),
            (
                "clf",
                LogisticRegression(max_iter=1000, random_state=42, C=1.0),
            ),
        ]
    )
    pipeline.fit(train_df["email_text"], train_df["label"])
    return pipeline


def run_ml_baseline(pipeline: Pipeline, test_df: pd.DataFrame) -> pd.DataFrame:
    """Apply a trained ML pipeline to a test set and return a results DataFrame."""
    predictions = pipeline.predict(test_df["email_text"])
    result_df = test_df[["email_id", "email_text", "label"]].copy()
    result_df = result_df.rename(columns={"label": "true_label"})
    result_df["ml_prediction"] = predictions
    return result_df


def evaluate_ml(results_df: pd.DataFrame) -> dict[str, object]:
    """Compute classification metrics for ML baseline predictions."""
    y_true = results_df["true_label"]
    y_pred = results_df["ml_prediction"]
    cm = confusion_matrix(y_true, y_pred, labels=["phishing", "legitimate"]).tolist()

    return {
        "ml_accuracy": round(float(accuracy_score(y_true, y_pred)), 4),
        "ml_precision": round(
            float(precision_score(y_true, y_pred, pos_label="phishing", zero_division=0)), 4
        ),
        "ml_recall": round(
            float(recall_score(y_true, y_pred, pos_label="phishing", zero_division=0)), 4
        ),
        "ml_f1": round(
            float(f1_score(y_true, y_pred, pos_label="phishing", zero_division=0)), 4
        ),
        "confusion_matrix_labels": ["phishing", "legitimate"],
        "confusion_matrix": cm,
        "train_size": int(len(results_df)),
    }
