"""Evaluation metrics and error analysis for LLM predictions."""

from __future__ import annotations

import pandas as pd
from sklearn.metrics import (
    accuracy_score,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
)


def evaluate_predictions(results_df: pd.DataFrame) -> dict[str, object]:
    """Compute classification metrics for LLM predictions against true labels."""
    valid = results_df[
        results_df["llm_classification"].isin(["phishing", "legitimate"])
    ].copy()

    if valid.empty:
        return {
            "total_analyzed": len(results_df),
            "valid_predictions": 0,
            "llm_accuracy": 0.0,
            "llm_precision": 0.0,
            "llm_recall": 0.0,
            "llm_f1": 0.0,
            "confusion_matrix": [[0, 0], [0, 0]],
            "parse_error_count": int(results_df.get("llm_parse_error", pd.Series()).sum()),
        }

    y_true = valid["true_label"]
    y_pred = valid["llm_classification"]

    cm = confusion_matrix(y_true, y_pred, labels=["phishing", "legitimate"]).tolist()

    return {
        "total_analyzed": len(results_df),
        "valid_predictions": len(valid),
        "parse_error_count": int(results_df["llm_parse_error"].sum()),
        "llm_accuracy": round(float(accuracy_score(y_true, y_pred)), 4),
        "llm_precision": round(
            float(precision_score(y_true, y_pred, pos_label="phishing", zero_division=0)), 4
        ),
        "llm_recall": round(
            float(recall_score(y_true, y_pred, pos_label="phishing", zero_division=0)), 4
        ),
        "llm_f1": round(
            float(f1_score(y_true, y_pred, pos_label="phishing", zero_division=0)), 4
        ),
        "confusion_matrix_labels": ["phishing", "legitimate"],
        "confusion_matrix": cm,
    }


def compare_with_baseline(
    results_df: pd.DataFrame,
    baseline_df: pd.DataFrame,
) -> dict[str, object]:
    """Return side-by-side accuracy comparison between LLM and rule baseline."""
    merged = results_df.merge(
        baseline_df[["email_id", "baseline_prediction", "baseline_score"]],
        on="email_id",
        how="inner",
    )
    if merged.empty:
        return {}

    valid_llm = merged[merged["llm_classification"].isin(["phishing", "legitimate"])]
    llm_acc = float(accuracy_score(valid_llm["true_label"], valid_llm["llm_classification"])) if not valid_llm.empty else 0.0
    baseline_acc = float(accuracy_score(merged["true_label"], merged["baseline_prediction"]))

    return {
        "emails_compared": len(merged),
        "llm_accuracy": round(llm_acc, 4),
        "baseline_accuracy": round(baseline_acc, 4),
        "llm_vs_baseline_delta": round(llm_acc - baseline_acc, 4),
    }


def generate_error_analysis(results_df: pd.DataFrame) -> str:
    """Generate a markdown error analysis report for false positives and negatives."""
    fp = results_df[
        (results_df["true_label"] == "legitimate")
        & (results_df["llm_classification"] == "phishing")
    ]
    fn = results_df[
        (results_df["true_label"] == "phishing")
        & (results_df["llm_classification"] == "legitimate")
    ]

    lines: list[str] = [
        "# Week 15 Error Analysis",
        "",
        f"Total analyzed: {len(results_df)}",
        f"False positives (legitimate predicted as phishing): {len(fp)}",
        f"False negatives (phishing predicted as legitimate): {len(fn)}",
        "",
    ]

    lines += ["## False Positives", ""]
    if fp.empty:
        lines.append("No false positives found.")
    else:
        for row in fp.head(5).itertuples(index=False):
            lines += [
                f"### Email ID {row.email_id}",
                f"**LLM explanation:** {row.llm_short_explanation}",
                f"**Email excerpt:** {str(row.email_text)[:300]}",
                "",
            ]

    lines += ["## False Negatives", ""]
    if fn.empty:
        lines.append("No false negatives found.")
    else:
        for row in fn.head(5).itertuples(index=False):
            lines += [
                f"### Email ID {row.email_id}",
                f"**LLM explanation:** {row.llm_short_explanation}",
                f"**Email excerpt:** {str(row.email_text)[:300]}",
                "",
            ]

    return "\n".join(lines)
