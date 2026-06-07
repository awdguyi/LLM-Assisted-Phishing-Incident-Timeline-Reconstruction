"""Run the final phishing analysis pipeline: Rule vs ML vs LLM, plus incident reconstruction."""

from __future__ import annotations

import json
import time
from pathlib import Path

import pandas as pd

from src.evaluate import compare_with_baseline, evaluate_predictions, generate_error_analysis
from src.incident_builder import build_incident_records, summarize_incidents
from src.json_parser import extract_classification, parse_llm_json
from src.llm_client import analyze_email_with_llm
from src.ml_baseline import evaluate_ml, run_ml_baseline, train_ml_baseline
from src.rule_baseline import run_baseline
from src.visualize_results import generate_final_dashboard

PROJECT_ROOT = Path(__file__).resolve().parents[1]
OUTPUTS_DIR = PROJECT_ROOT / "outputs"
PROCESSED_PATH = PROJECT_ROOT / "data" / "processed" / "sampled_emails.csv"

TRAIN_SIZE = 350
TEST_SIZE = 150
API_CALL_DELAY = 0.3


def _analyze_batch_llm(emails_df: pd.DataFrame, label: str = "") -> list[dict[str, object]]:
    """Call the Claude API for each email and return result dicts."""
    results: list[dict[str, object]] = []
    total = len(emails_df)
    for i, row in enumerate(emails_df.itertuples(index=False), start=1):
        print(f"  [{label}] {i}/{total} (id={row.email_id})...", end=" ")
        try:
            raw = analyze_email_with_llm(str(row.email_text))
            parsed = parse_llm_json(raw)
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


def main() -> None:
    """Execute the full final pipeline."""
    OUTPUTS_DIR.mkdir(parents=True, exist_ok=True)

    print("=" * 60)
    print("Final Pipeline: Rule vs ML vs LLM")
    print("=" * 60)

    # Load full dataset
    print(f"\nLoading {PROCESSED_PATH.name}...")
    all_df = pd.read_csv(PROCESSED_PATH)
    print(f"Total emails: {len(all_df)} | Phishing: {(all_df['label']=='phishing').sum()} | Legitimate: {(all_df['label']=='legitimate').sum()}")

    train_df = all_df.iloc[:TRAIN_SIZE].copy()
    test_df = all_df.iloc[TRAIN_SIZE:TRAIN_SIZE + TEST_SIZE].copy()
    print(f"Train set: {len(train_df)} | Test set: {len(test_df)}")

    # --- ML Baseline ---
    print("\n[1/4] Training ML baseline (TF-IDF + Logistic Regression)...")
    ml_pipeline = train_ml_baseline(train_df)
    ml_results_df = run_ml_baseline(ml_pipeline, test_df)
    ml_metrics = evaluate_ml(ml_results_df)
    ml_results_path = OUTPUTS_DIR / "final_ml_results.csv"
    ml_results_df.to_csv(ml_results_path, index=False)
    print(f"  ML Accuracy: {ml_metrics['ml_accuracy']} | F1: {ml_metrics['ml_f1']}")

    # --- Rule Baseline ---
    print("\n[2/4] Running rule baseline on test set...")
    rule_results_df = run_baseline(test_df.rename(columns={"label": "label"}))
    rule_accuracy = float((rule_results_df["baseline_prediction"] == rule_results_df["true_label"]).mean())
    rule_results_path = OUTPUTS_DIR / "final_rule_results.csv"
    rule_results_df.to_csv(rule_results_path, index=False)
    print(f"  Rule Accuracy: {round(rule_accuracy, 4)}")

    # --- LLM Analysis (all 500 for incident reconstruction) ---
    print(f"\n[3/4] Running LLM on all {len(all_df)} emails...")
    print("  (This takes ~8–10 minutes and costs ~$0.25)")
    all_llm_results = _analyze_batch_llm(all_df, label="LLM")
    all_llm_df = pd.DataFrame(all_llm_results)
    all_llm_path = OUTPUTS_DIR / "final_llm_results.csv"
    all_llm_df.to_csv(all_llm_path, index=False)
    print(f"  LLM results saved: {all_llm_path.name}")

    # Extract test set LLM results for fair comparison
    test_ids = set(test_df["email_id"].tolist())
    llm_test_df = all_llm_df[all_llm_df["email_id"].isin(test_ids)].copy()
    llm_metrics = evaluate_predictions(llm_test_df)
    print(f"  LLM Accuracy (test): {llm_metrics['llm_accuracy']} | F1: {llm_metrics['llm_f1']}")

    # --- Incident Reconstruction ---
    print("\n[4/4] Building incident records from all phishing emails...")
    incidents = build_incident_records(all_llm_df)
    incidents_path = OUTPUTS_DIR / "incident_records.json"
    incidents_path.write_text(json.dumps(incidents, indent=2), encoding="utf-8")
    print(f"  {len(incidents)} incidents built from {int(all_llm_df['llm_classification'].eq('phishing').sum())} phishing emails")
    print(summarize_incidents(incidents))

    # --- Save Final Metrics ---
    final_metrics = {
        "test_set_size": len(test_df),
        "train_set_size": len(train_df),
        "rule_baseline": {
            "accuracy": round(rule_accuracy, 4),
        },
        "ml_baseline": ml_metrics,
        "llm": llm_metrics,
        "incident_count": len(incidents),
        "total_phishing_analyzed": int(all_llm_df["llm_classification"].eq("phishing").sum()),
    }
    final_metrics_path = OUTPUTS_DIR / "final_evaluation_metrics.json"
    final_metrics_path.write_text(json.dumps(final_metrics, indent=2), encoding="utf-8")

    # Error analysis for LLM
    error_md = generate_error_analysis(llm_test_df)
    (OUTPUTS_DIR / "final_error_analysis.md").write_text(error_md, encoding="utf-8")

    # --- Dashboard ---
    print("\nGenerating final dashboard...")
    generate_final_dashboard(
        all_llm_path=all_llm_path,
        ml_results_path=ml_results_path,
        rule_results_path=rule_results_path,
        incidents=incidents,
        final_metrics=final_metrics,
        output_path=OUTPUTS_DIR / "final_dashboard.html",
    )

    # --- Summary ---
    print("\n" + "=" * 60)
    print("FINAL RESULTS SUMMARY")
    print("=" * 60)
    print(f"{'Method':<25} {'Accuracy':>9} {'Precision':>10} {'Recall':>8} {'F1':>8}")
    print("-" * 62)
    print(f"{'Rule Baseline':<25} {rule_accuracy:>9.4f} {'—':>10} {'—':>8} {'—':>8}")
    print(f"{'ML (TF-IDF + LR)':<25} {ml_metrics['ml_accuracy']:>9.4f} {ml_metrics['ml_precision']:>10.4f} {ml_metrics['ml_recall']:>8.4f} {ml_metrics['ml_f1']:>8.4f}")
    print(f"{'LLM (Claude Haiku)':<25} {llm_metrics['llm_accuracy']:>9.4f} {llm_metrics['llm_precision']:>10.4f} {llm_metrics['llm_recall']:>8.4f} {llm_metrics['llm_f1']:>8.4f}")
    print("=" * 60)
    print(f"\nIncident records: {len(incidents)} attack campaigns identified")
    print(f"Output: {OUTPUTS_DIR / 'final_dashboard.html'}")


if __name__ == "__main__":
    main()
