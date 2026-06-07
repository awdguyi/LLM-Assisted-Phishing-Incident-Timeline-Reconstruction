"""Run the Week 15 LLM-powered phishing email analysis pipeline."""

from __future__ import annotations

import json
import time
from pathlib import Path

import pandas as pd

from src.evaluate import compare_with_baseline, evaluate_predictions, generate_error_analysis
from src.json_parser import extract_classification, parse_llm_json
from src.llm_client import analyze_email_with_llm
from src.visualize_results import generate_week15_dashboard

PROJECT_ROOT = Path(__file__).resolve().parents[1]
OUTPUTS_DIR = PROJECT_ROOT / "outputs"
PROCESSED_PATH = PROJECT_ROOT / "data" / "processed" / "sampled_emails.csv"
BASELINE_PATH = OUTPUTS_DIR / "baseline_results.csv"

SAMPLE_SIZE = 20
API_CALL_DELAY = 0.3


def _analyze_batch(emails_df: pd.DataFrame) -> list[dict[str, object]]:
    """Call the LLM for each email and return a list of result dicts."""
    results: list[dict[str, object]] = []
    total = len(emails_df)

    for i, row in enumerate(emails_df.itertuples(index=False), start=1):
        print(f"  Analyzing email {i}/{total} (id={row.email_id})...", end=" ")
        try:
            raw_response = analyze_email_with_llm(str(row.email_text))
            parsed = parse_llm_json(raw_response)
            classification = extract_classification(parsed)
            parse_error = bool(parsed.get("parse_error", False))
            print("ok" if not parse_error else "parse_error")
        except Exception as exc:
            print(f"error: {exc}")
            parsed = {}
            classification = "unknown"
            parse_error = True

        results.append(
            {
                "email_id": row.email_id,
                "email_text": row.email_text,
                "true_label": row.label,
                "llm_classification": classification,
                "llm_risk_score": parsed.get("risk_score", 0),
                "llm_attack_intent": parsed.get("attack_intent", "unknown"),
                "llm_attack_timeline": json.dumps(parsed.get("attack_timeline", [])),
                "llm_key_indicators": json.dumps(parsed.get("key_indicators", [])),
                "llm_recommended_actions": json.dumps(parsed.get("recommended_actions", [])),
                "llm_short_explanation": parsed.get("short_explanation", ""),
                "llm_parse_error": parse_error,
            }
        )
        if i < total:
            time.sleep(API_CALL_DELAY)

    return results


def main(sample_size: int = SAMPLE_SIZE) -> None:
    """Execute the Week 15 LLM analysis pipeline."""
    OUTPUTS_DIR.mkdir(parents=True, exist_ok=True)

    print(f"Loading processed emails from {PROCESSED_PATH.name}...")
    emails_df = pd.read_csv(PROCESSED_PATH)
    sample_df = emails_df.head(sample_size).copy()
    print(f"Loaded {len(sample_df)} emails for analysis.")

    print(f"\nCalling Claude API for {len(sample_df)} emails...")
    results = _analyze_batch(sample_df)
    results_df = pd.DataFrame(results)

    llm_results_path = OUTPUTS_DIR / "llm_results.csv"
    results_df.to_csv(llm_results_path, index=False)
    print(f"\nLLM results saved to {llm_results_path.name}")

    print("\nEvaluating predictions...")
    metrics = evaluate_predictions(results_df)

    baseline_df = pd.read_csv(BASELINE_PATH) if BASELINE_PATH.exists() else pd.DataFrame()
    comparison = compare_with_baseline(results_df, baseline_df) if not baseline_df.empty else {}

    evaluation = {**metrics, "baseline_comparison": comparison}
    eval_path = OUTPUTS_DIR / "evaluation_metrics.json"
    eval_path.write_text(json.dumps(evaluation, indent=2), encoding="utf-8")
    print(f"Evaluation metrics saved to {eval_path.name}")

    error_md = generate_error_analysis(results_df)
    error_path = OUTPUTS_DIR / "error_analysis.md"
    error_path.write_text(error_md, encoding="utf-8")
    print(f"Error analysis saved to {error_path.name}")

    dashboard_path = OUTPUTS_DIR / "week15_dashboard.html"
    generate_week15_dashboard(
        results_path=llm_results_path,
        baseline_path=BASELINE_PATH if BASELINE_PATH.exists() else None,
        evaluation=evaluation,
        output_path=dashboard_path,
    )
    print(f"Dashboard saved to {dashboard_path.name}")

    print("\n--- Week 15 Summary ---")
    print(f"Emails analyzed:   {metrics['total_analyzed']}")
    print(f"Valid predictions: {metrics['valid_predictions']}")
    print(f"Parse errors:      {metrics['parse_error_count']}")
    print(f"LLM Accuracy:      {metrics['llm_accuracy']}")
    print(f"LLM Precision:     {metrics['llm_precision']}")
    print(f"LLM Recall:        {metrics['llm_recall']}")
    print(f"LLM F1:            {metrics['llm_f1']}")
    if comparison:
        print(f"Baseline Accuracy: {comparison['baseline_accuracy']}")
        print(f"LLM vs Baseline:   {comparison['llm_vs_baseline_delta']:+.4f}")


if __name__ == "__main__":
    main()
