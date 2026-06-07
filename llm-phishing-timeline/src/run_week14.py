"""Run the Week 14 phishing email prototype pipeline."""

from __future__ import annotations

import json
from pathlib import Path

from src.llm_prompt import build_analysis_prompt
from src.load_data import load_email_dataset
from src.preprocess import create_sample_dataset
from src.rule_baseline import run_baseline
from src.visualize_results import generate_week14_dashboard


PROJECT_ROOT = Path(__file__).resolve().parents[1]
OUTPUTS_DIR = PROJECT_ROOT / "outputs"


def _build_sample_analysis_output(sample_row: object, baseline_row: object) -> dict[str, object]:
    """Create a visible Week 14 sample analysis using baseline evidence only."""
    matched_keywords = str(getattr(baseline_row, "matched_keywords", "") or "")
    indicators = [
        keyword.strip()
        for keyword in matched_keywords.split(";")
        if keyword.strip() and keyword.strip().lower() != "nan"
    ]
    prediction = str(getattr(baseline_row, "baseline_prediction"))
    score = int(getattr(baseline_row, "baseline_score"))

    if prediction == "phishing":
        attack_intent = "unknown"
        timeline = [
            {
                "stage": "lure",
                "evidence": "The rule baseline matched phishing-related language in the email.",
            },
            {
                "stage": "malicious action",
                "evidence": f"Matched indicators: {', '.join(indicators)}",
            },
        ]
        actions = [
            "Do not click links or open attachments.",
            "Report the email to the security team for review.",
        ]
        explanation = "The Week 14 rule baseline classified this email as phishing based on matched keywords."
    else:
        attack_intent = "benign"
        timeline = [
            {
                "stage": "benign communication",
                "evidence": "The Week 14 rule baseline did not find enough phishing indicators.",
            }
        ]
        actions = [
            "No immediate action required from the baseline result.",
            "Review manually if the sender or context is unexpected.",
        ]
        explanation = "The Week 14 rule baseline classified this email as legitimate or low risk."

    return {
        "email_id": int(getattr(sample_row, "email_id")),
        "classification": prediction,
        "risk_score": score,
        "attack_intent": attack_intent,
        "attack_timeline": timeline,
        "key_indicators": indicators,
        "recommended_actions": actions,
        "short_explanation": explanation,
    }


def _write_run_summary(
    path: Path,
    total_rows: int,
    sampled_rows: int,
    phishing_count: int,
    legitimate_count: int,
    baseline_output_path: Path,
    sample_prompt_path: Path,
    sample_analysis_path: Path,
) -> None:
    """Write a short markdown summary so results are easy to inspect in VS Code."""
    path.write_text(
        "\n".join(
            [
                "# Week 14 Run Summary",
                "",
                f"- Total loaded rows: {total_rows}",
                f"- Sampled rows: {sampled_rows}",
                f"- Phishing count: {phishing_count}",
                f"- Legitimate count: {legitimate_count}",
                f"- Baseline results: `{baseline_output_path.name}`",
                f"- Sample LLM prompt: `{sample_prompt_path.name}`",
                f"- Sample analysis output: `{sample_analysis_path.name}`",
                "",
                "Note: Week 14 does not call a real LLM API. The sample analysis output is generated from the rule-based baseline for demonstration.",
            ]
        ),
        encoding="utf-8",
    )


def main() -> None:
    """Execute dataset loading, preprocessing, baseline, and prompt generation."""
    OUTPUTS_DIR.mkdir(parents=True, exist_ok=True)

    df = load_email_dataset(source="auto")
    sampled_df = create_sample_dataset(df, sample_size=500)

    processed_output_path = OUTPUTS_DIR / "sample_processed_emails.csv"
    baseline_output_path = OUTPUTS_DIR / "baseline_results.csv"
    sample_prompt_path = OUTPUTS_DIR / "sample_llm_prompt.md"
    sample_analysis_path = OUTPUTS_DIR / "sample_analysis_output.json"
    run_summary_path = OUTPUTS_DIR / "week14_run_summary.md"
    dashboard_path = OUTPUTS_DIR / "week14_dashboard.html"

    sampled_df.to_csv(processed_output_path, index=False)

    baseline_df = run_baseline(sampled_df)
    baseline_df.to_csv(baseline_output_path, index=False)

    phishing_rows = sampled_df[sampled_df["label"] == "phishing"]
    sample_row = phishing_rows.iloc[0] if not phishing_rows.empty else sampled_df.iloc[0]
    prompt = build_analysis_prompt(str(sample_row["email_text"]))
    sample_prompt_path.write_text(prompt, encoding="utf-8")

    baseline_match = baseline_df[baseline_df["email_id"] == sample_row["email_id"]]
    baseline_row = baseline_match.iloc[0] if not baseline_match.empty else baseline_df.iloc[0]
    sample_analysis = _build_sample_analysis_output(
        sample_row=sample_row,
        baseline_row=baseline_row,
    )
    sample_analysis_path.write_text(
        json.dumps(sample_analysis, indent=2),
        encoding="utf-8",
    )

    phishing_count = int((sampled_df["label"] == "phishing").sum())
    legitimate_count = int((sampled_df["label"] == "legitimate").sum())
    _write_run_summary(
        path=run_summary_path,
        total_rows=len(df),
        sampled_rows=len(sampled_df),
        phishing_count=phishing_count,
        legitimate_count=legitimate_count,
        baseline_output_path=baseline_output_path,
        sample_prompt_path=sample_prompt_path,
        sample_analysis_path=sample_analysis_path,
    )
    generate_week14_dashboard(
        processed_path=processed_output_path,
        baseline_path=baseline_output_path,
        output_path=dashboard_path,
    )

    print(f"total loaded rows: {len(df)}")
    print(f"sampled rows: {len(sampled_df)}")
    print(f"phishing count: {phishing_count}")
    print(f"legitimate count: {legitimate_count}")
    print(f"baseline output path: {baseline_output_path}")
    print(f"sample prompt path: {sample_prompt_path}")
    print(f"sample analysis output path: {sample_analysis_path}")
    print(f"run summary path: {run_summary_path}")
    print(f"dashboard path: {dashboard_path}")


if __name__ == "__main__":
    main()
