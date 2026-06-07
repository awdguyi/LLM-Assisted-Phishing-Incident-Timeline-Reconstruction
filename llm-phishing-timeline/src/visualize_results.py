"""Generate visual summary reports from pipeline output files."""

from __future__ import annotations

import html
import json
from collections import Counter
from pathlib import Path

import pandas as pd
from sklearn.metrics import accuracy_score, confusion_matrix, f1_score, precision_score, recall_score


PROJECT_ROOT = Path(__file__).resolve().parents[1]
OUTPUTS_DIR = PROJECT_ROOT / "outputs"


def _percentage(value: int, total: int) -> float:
    """Return a percentage while avoiding division by zero."""
    return round((value / total) * 100, 1) if total else 0.0


def _bar_chart(title: str, counts: dict[str, int], colors: dict[str, str]) -> str:
    """Build a simple horizontal bar chart as HTML."""
    total = sum(counts.values())
    rows = []
    for label, count in counts.items():
        pct = _percentage(count, total)
        color = colors.get(label, "#64748b")
        rows.append(
            f"""
            <div class="bar-row">
              <div class="bar-label">{html.escape(label)}</div>
              <div class="bar-track">
                <div class="bar-fill" style="width: {pct}%; background: {color};"></div>
              </div>
              <div class="bar-value">{count} ({pct}%)</div>
            </div>
            """
        )

    return f"""
    <section class="panel">
      <h2>{html.escape(title)}</h2>
      {''.join(rows)}
    </section>
    """


def _metric_cards(metrics: dict[str, float], total_rows: int) -> str:
    """Build metric cards for model-quality style baseline values."""
    cards = [("Rows", f"{total_rows}")]
    cards.extend((name, f"{value:.3f}") for name, value in metrics.items())
    return "".join(
        f"""
        <div class="metric-card">
          <div class="metric-label">{html.escape(label)}</div>
          <div class="metric-value">{html.escape(value)}</div>
        </div>
        """
        for label, value in cards
    )


def _confusion_matrix_table(labels: list[str], matrix: list[list[int]]) -> str:
    """Build a confusion matrix table."""
    header = "".join(f"<th>Predicted {html.escape(label)}</th>" for label in labels)
    rows = []
    for index, label in enumerate(labels):
        cells = "".join(f"<td>{matrix[index][col_index]}</td>" for col_index in range(len(labels)))
        rows.append(f"<tr><th>Actual {html.escape(label)}</th>{cells}</tr>")

    return f"""
    <section class="panel">
      <h2>Confusion Matrix</h2>
      <table>
        <thead><tr><th></th>{header}</tr></thead>
        <tbody>{''.join(rows)}</tbody>
      </table>
    </section>
    """


def _keyword_table(baseline_df: pd.DataFrame) -> str:
    """Build a table of matched phishing keywords."""
    counter: Counter[str] = Counter()
    for value in baseline_df["matched_keywords"].dropna():
        for keyword in str(value).split(";"):
            cleaned = keyword.strip()
            if cleaned:
                counter[cleaned] += 1

    rows = [
        f"<tr><td>{html.escape(keyword)}</td><td>{count}</td></tr>"
        for keyword, count in counter.most_common(10)
    ]
    if not rows:
        rows.append("<tr><td colspan=\"2\">No keyword matches found.</td></tr>")

    return f"""
    <section class="panel">
      <h2>Top Matched Keywords</h2>
      <table>
        <thead><tr><th>Keyword</th><th>Matches</th></tr></thead>
        <tbody>{''.join(rows)}</tbody>
      </table>
    </section>
    """


def _sample_rows_table(baseline_df: pd.DataFrame) -> str:
    """Build a compact table of high-scoring baseline examples."""
    columns = ["email_id", "true_label", "baseline_prediction", "baseline_score", "matched_keywords"]
    examples = baseline_df.sort_values("baseline_score", ascending=False).head(8)
    rows = []
    for row in examples[columns].itertuples(index=False):
        rows.append(
            "<tr>"
            f"<td>{row.email_id}</td>"
            f"<td>{html.escape(str(row.true_label))}</td>"
            f"<td>{html.escape(str(row.baseline_prediction))}</td>"
            f"<td>{row.baseline_score}</td>"
            f"<td>{html.escape('' if pd.isna(row.matched_keywords) else str(row.matched_keywords))}</td>"
            "</tr>"
        )

    return f"""
    <section class="panel wide">
      <h2>Highest Baseline Scores</h2>
      <table>
        <thead>
          <tr>
            <th>Email ID</th>
            <th>True Label</th>
            <th>Prediction</th>
            <th>Score</th>
            <th>Matched Keywords</th>
          </tr>
        </thead>
        <tbody>{''.join(rows)}</tbody>
      </table>
    </section>
    """


def _safe_float(val: object, default: float = 0.0) -> float:
    """Convert an object value to float, returning default on failure."""
    if isinstance(val, (int, float)):
        return float(val)
    return default


def _safe_int(val: object, default: int = 0) -> int:
    """Convert an object value to int, returning default on failure."""
    if isinstance(val, (int, float)):
        return int(val)
    return default


def _save_json_summary(path: Path, summary: dict[str, object]) -> None:
    """Save dashboard numbers as machine-readable JSON."""
    path.write_text(json.dumps(summary, indent=2), encoding="utf-8")


def generate_week14_dashboard(
    processed_path: Path | None = None,
    baseline_path: Path | None = None,
    output_path: Path | None = None,
) -> Path:
    """Generate an HTML dashboard and JSON summary from Week 14 outputs."""
    processed_path = processed_path or OUTPUTS_DIR / "sample_processed_emails.csv"
    baseline_path = baseline_path or OUTPUTS_DIR / "baseline_results.csv"
    output_path = output_path or OUTPUTS_DIR / "week14_dashboard.html"

    processed_df = pd.read_csv(processed_path)
    baseline_df = pd.read_csv(baseline_path)
    total_rows = len(processed_df)

    label_counts = processed_df["label"].value_counts().reindex(["phishing", "legitimate"], fill_value=0)
    prediction_counts = baseline_df["baseline_prediction"].value_counts().reindex(
        ["phishing", "legitimate"],
        fill_value=0,
    )

    labels = ["phishing", "legitimate"]
    matrix = confusion_matrix(
        baseline_df["true_label"],
        baseline_df["baseline_prediction"],
        labels=labels,
    ).tolist()
    metrics = {
        "Accuracy": accuracy_score(baseline_df["true_label"], baseline_df["baseline_prediction"]),
        "Precision": precision_score(
            baseline_df["true_label"],
            baseline_df["baseline_prediction"],
            pos_label="phishing",
            zero_division=0,
        ),
        "Recall": recall_score(
            baseline_df["true_label"],
            baseline_df["baseline_prediction"],
            pos_label="phishing",
            zero_division=0,
        ),
        "F1": f1_score(
            baseline_df["true_label"],
            baseline_df["baseline_prediction"],
            pos_label="phishing",
            zero_division=0,
        ),
    }

    summary = {
        "total_rows": total_rows,
        "label_counts": label_counts.to_dict(),
        "prediction_counts": prediction_counts.to_dict(),
        "confusion_matrix_labels": labels,
        "confusion_matrix": matrix,
        "metrics": {key: round(value, 4) for key, value in metrics.items()},
    }
    _save_json_summary(OUTPUTS_DIR / "week14_metrics_summary.json", summary)

    colors = {"phishing": "#dc2626", "legitimate": "#059669"}
    html_text = f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Week 14 Phishing Analysis Dashboard</title>
  <style>
    :root {{
      color-scheme: light;
      font-family: Arial, Helvetica, sans-serif;
      background: #f8fafc;
      color: #0f172a;
    }}
    body {{
      margin: 0;
      background: #f8fafc;
    }}
    header {{
      padding: 28px 32px 18px;
      border-bottom: 1px solid #dbe3ef;
      background: #ffffff;
    }}
    h1 {{
      margin: 0 0 8px;
      font-size: 28px;
      letter-spacing: 0;
    }}
    h2 {{
      margin: 0 0 18px;
      font-size: 18px;
      letter-spacing: 0;
    }}
    p {{
      margin: 0;
      color: #475569;
      line-height: 1.5;
    }}
    main {{
      display: grid;
      grid-template-columns: repeat(2, minmax(0, 1fr));
      gap: 18px;
      padding: 22px 32px 36px;
    }}
    .metrics {{
      grid-column: 1 / -1;
      display: grid;
      grid-template-columns: repeat(5, minmax(120px, 1fr));
      gap: 14px;
    }}
    .metric-card,
    .panel {{
      background: #ffffff;
      border: 1px solid #dbe3ef;
      border-radius: 8px;
      box-shadow: 0 1px 2px rgba(15, 23, 42, 0.04);
    }}
    .metric-card {{
      padding: 16px;
    }}
    .metric-label {{
      color: #64748b;
      font-size: 13px;
      margin-bottom: 8px;
    }}
    .metric-value {{
      font-size: 28px;
      font-weight: 700;
    }}
    .panel {{
      padding: 18px;
    }}
    .wide {{
      grid-column: 1 / -1;
    }}
    .bar-row {{
      display: grid;
      grid-template-columns: 110px 1fr 110px;
      align-items: center;
      gap: 12px;
      margin: 14px 0;
    }}
    .bar-label {{
      font-weight: 600;
    }}
    .bar-track {{
      height: 18px;
      overflow: hidden;
      border-radius: 5px;
      background: #e2e8f0;
    }}
    .bar-fill {{
      height: 100%;
      min-width: 2px;
    }}
    .bar-value {{
      color: #475569;
      font-variant-numeric: tabular-nums;
      text-align: right;
    }}
    table {{
      width: 100%;
      border-collapse: collapse;
      font-size: 14px;
    }}
    th,
    td {{
      padding: 10px;
      border-bottom: 1px solid #e2e8f0;
      text-align: left;
      vertical-align: top;
    }}
    th {{
      color: #334155;
      background: #f8fafc;
      font-weight: 700;
    }}
    @media (max-width: 860px) {{
      main,
      .metrics {{
        grid-template-columns: 1fr;
      }}
      .wide,
      .metrics {{
        grid-column: auto;
      }}
      .bar-row {{
        grid-template-columns: 1fr;
      }}
      .bar-value {{
        text-align: left;
      }}
    }}
  </style>
</head>
<body>
  <header>
    <h1>Week 14 Phishing Analysis Dashboard</h1>
    <p>Dataset loading, preprocessing, rule-based baseline, and prompt generation summary.</p>
  </header>
  <main>
    <section class="metrics">
      {_metric_cards(metrics, total_rows)}
    </section>
    {_bar_chart("Ground Truth Label Distribution", label_counts.to_dict(), colors)}
    {_bar_chart("Rule Baseline Prediction Distribution", prediction_counts.to_dict(), colors)}
    {_confusion_matrix_table(labels, matrix)}
    {_keyword_table(baseline_df)}
    {_sample_rows_table(baseline_df)}
  </main>
</body>
</html>
"""

    output_path.write_text(html_text, encoding="utf-8")
    return output_path


def _llm_results_table(results_df: pd.DataFrame) -> str:
    """Build a table showing per-email LLM predictions."""
    columns = ["email_id", "true_label", "llm_classification", "llm_risk_score", "llm_attack_intent"]
    display = results_df[columns].head(20)
    rows = []
    for row in display.itertuples(index=False):
        match_color = "#059669" if str(row.true_label) == str(row.llm_classification) else "#dc2626"
        rows.append(
            "<tr>"
            f"<td>{row.email_id}</td>"
            f"<td>{html.escape(str(row.true_label))}</td>"
            f"<td style='color:{match_color};font-weight:600'>{html.escape(str(row.llm_classification))}</td>"
            f"<td>{row.llm_risk_score}</td>"
            f"<td>{html.escape(str(row.llm_attack_intent))}</td>"
            "</tr>"
        )
    return f"""
    <section class="panel wide">
      <h2>LLM Prediction Results (first 20)</h2>
      <table>
        <thead>
          <tr>
            <th>Email ID</th><th>True Label</th><th>LLM Prediction</th>
            <th>Risk Score</th><th>Attack Intent</th>
          </tr>
        </thead>
        <tbody>{''.join(rows)}</tbody>
      </table>
    </section>
    """


def _comparison_table(comparison: dict[str, object]) -> str:
    """Build a side-by-side metric comparison card."""
    if not comparison:
        return ""
    rows = "".join(
        f"<tr><td>{html.escape(str(k))}</td><td>{html.escape(str(v))}</td></tr>"
        for k, v in comparison.items()
    )
    return f"""
    <section class="panel wide">
      <h2>LLM vs Baseline Comparison</h2>
      <table>
        <thead><tr><th>Metric</th><th>Value</th></tr></thead>
        <tbody>{rows}</tbody>
      </table>
    </section>
    """


def generate_week15_dashboard(
    results_path: Path | None = None,
    baseline_path: Path | None = None,
    evaluation: dict[str, object] | None = None,
    output_path: Path | None = None,
) -> Path:
    """Generate an HTML dashboard for Week 15 LLM analysis results."""
    results_path = results_path or OUTPUTS_DIR / "llm_results.csv"
    output_path = output_path or OUTPUTS_DIR / "week15_dashboard.html"
    evaluation = evaluation or {}

    results_df = pd.read_csv(results_path)

    llm_pred_counts: dict[str, int] = {
        str(k): int(v)
        for k, v in results_df["llm_classification"]
        .value_counts()
        .reindex(["phishing", "legitimate", "unknown"], fill_value=0)
        .items()
    }
    true_counts: dict[str, int] = {
        str(k): int(v)
        for k, v in results_df["true_label"]
        .value_counts()
        .reindex(["phishing", "legitimate"], fill_value=0)
        .items()
    }
    intent_counts: dict[str, int] = {
        str(k): int(v)
        for k, v in results_df["llm_attack_intent"].value_counts().items()
    }

    llm_metrics: dict[str, float] = {
        "Accuracy": _safe_float(evaluation.get("llm_accuracy")),
        "Precision": _safe_float(evaluation.get("llm_precision")),
        "Recall": _safe_float(evaluation.get("llm_recall")),
        "F1": _safe_float(evaluation.get("llm_f1")),
    }
    raw_comparison = evaluation.get("baseline_comparison", {})
    comparison: dict[str, object] = raw_comparison if isinstance(raw_comparison, dict) else {}

    colors = {"phishing": "#dc2626", "legitimate": "#059669", "unknown": "#64748b"}
    intent_colors: dict[str, str] = {}

    _save_json_summary(OUTPUTS_DIR / "week15_metrics_summary.json", evaluation)

    html_text = f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Week 15 LLM Analysis Dashboard</title>
  <style>
    :root {{
      font-family: Arial, Helvetica, sans-serif;
      background: #f8fafc;
      color: #0f172a;
    }}
    body {{ margin: 0; background: #f8fafc; }}
    header {{
      padding: 28px 32px 18px;
      border-bottom: 1px solid #dbe3ef;
      background: #ffffff;
    }}
    h1 {{ margin: 0 0 8px; font-size: 28px; }}
    h2 {{ margin: 0 0 18px; font-size: 18px; }}
    p {{ margin: 0; color: #475569; line-height: 1.5; }}
    main {{
      display: grid;
      grid-template-columns: repeat(2, minmax(0, 1fr));
      gap: 18px;
      padding: 22px 32px 36px;
    }}
    .metrics {{
      grid-column: 1 / -1;
      display: grid;
      grid-template-columns: repeat(5, minmax(120px, 1fr));
      gap: 14px;
    }}
    .metric-card, .panel {{
      background: #ffffff;
      border: 1px solid #dbe3ef;
      border-radius: 8px;
      box-shadow: 0 1px 2px rgba(15,23,42,0.04);
    }}
    .metric-card {{ padding: 16px; }}
    .metric-label {{ color: #64748b; font-size: 13px; margin-bottom: 8px; }}
    .metric-value {{ font-size: 28px; font-weight: 700; }}
    .panel {{ padding: 18px; }}
    .wide {{ grid-column: 1 / -1; }}
    .bar-row {{
      display: grid;
      grid-template-columns: 140px 1fr 110px;
      align-items: center;
      gap: 12px;
      margin: 14px 0;
    }}
    .bar-label {{ font-weight: 600; }}
    .bar-track {{ height: 18px; overflow: hidden; border-radius: 5px; background: #e2e8f0; }}
    .bar-fill {{ height: 100%; min-width: 2px; }}
    .bar-value {{ color: #475569; text-align: right; }}
    table {{ width: 100%; border-collapse: collapse; font-size: 14px; }}
    th, td {{ padding: 10px; border-bottom: 1px solid #e2e8f0; text-align: left; vertical-align: top; }}
    th {{ color: #334155; background: #f8fafc; font-weight: 700; }}
  </style>
</head>
<body>
  <header>
    <h1>Week 15 LLM Analysis Dashboard</h1>
    <p>Claude API phishing email analysis — {len(results_df)} emails analyzed.</p>
  </header>
  <main>
    <section class="metrics">
      {_metric_cards(llm_metrics, len(results_df))}
    </section>
    {_bar_chart("Ground Truth Label Distribution", true_counts, colors)}
    {_bar_chart("LLM Prediction Distribution", llm_pred_counts, colors)}
    {_bar_chart("Detected Attack Intent", intent_counts, intent_colors)}
    {_llm_results_table(results_df)}
    {_comparison_table(comparison)}
  </main>
</body>
</html>
"""
    output_path.write_text(html_text, encoding="utf-8")
    return output_path


def _three_method_table(final_metrics: dict[str, object]) -> str:
    """Build a three-method comparison table."""
    rule = final_metrics.get("rule_baseline") or {}
    ml = final_metrics.get("ml_baseline") or {}
    llm = final_metrics.get("llm") or {}

    def cell(val: object) -> str:
        return f"{float(val):.4f}" if isinstance(val, (int, float)) else "—"

    rows = [
        ("Rule Baseline", cell(rule.get("accuracy") if isinstance(rule, dict) else None), "—", "—", "—"),
        ("ML (TF-IDF + LR)", cell(ml.get("ml_accuracy") if isinstance(ml, dict) else None), cell(ml.get("ml_precision") if isinstance(ml, dict) else None), cell(ml.get("ml_recall") if isinstance(ml, dict) else None), cell(ml.get("ml_f1") if isinstance(ml, dict) else None)),
        ("LLM (Claude Haiku)", cell(llm.get("llm_accuracy") if isinstance(llm, dict) else None), cell(llm.get("llm_precision") if isinstance(llm, dict) else None), cell(llm.get("llm_recall") if isinstance(llm, dict) else None), cell(llm.get("llm_f1") if isinstance(llm, dict) else None)),
    ]
    tr = "".join(
        f"<tr><td><strong>{r[0]}</strong></td><td>{r[1]}</td><td>{r[2]}</td><td>{r[3]}</td><td>{r[4]}</td></tr>"
        for r in rows
    )
    return f"""
    <section class="panel wide">
      <h2>Three-Method Comparison (Test Set: {_safe_int(final_metrics.get('test_set_size'))} emails)</h2>
      <table>
        <thead><tr><th>Method</th><th>Accuracy</th><th>Precision</th><th>Recall</th><th>F1</th></tr></thead>
        <tbody>{tr}</tbody>
      </table>
    </section>
    """


def _incident_table(incidents: list[dict[str, object]]) -> str:
    """Build a summary table of incident records."""
    rows = []
    for inc in incidents[:15]:
        rows.append(
            f"<tr>"
            f"<td><strong>{html.escape(str(inc['incident_id']))}</strong></td>"
            f"<td>{html.escape(str(inc['attack_intent']))}</td>"
            f"<td>{_safe_int(inc['email_count'])}</td>"
            f"<td>{_safe_float(inc['avg_risk_score']):.1f}</td>"
            f"<td>{_safe_float(inc['max_risk_score']):.0f}</td>"
            f"</tr>"
        )
    return f"""
    <section class="panel wide">
      <h2>Incident Records ({len(incidents)} Attack Campaigns Identified)</h2>
      <table>
        <thead>
          <tr><th>Incident ID</th><th>Attack Intent</th><th>Emails</th><th>Avg Risk</th><th>Max Risk</th></tr>
        </thead>
        <tbody>{''.join(rows)}</tbody>
      </table>
    </section>
    """


def generate_final_dashboard(
    all_llm_path: Path,
    ml_results_path: Path,
    rule_results_path: Path,
    incidents: list[dict[str, object]],
    final_metrics: dict[str, object],
    output_path: Path,
) -> Path:
    """Generate the final HTML dashboard comparing all three methods."""
    llm_df = pd.read_csv(all_llm_path)
    ml_df = pd.read_csv(ml_results_path)

    intent_counts: dict[str, int] = {
        str(k): int(v)
        for k, v in llm_df[llm_df["llm_classification"] == "phishing"]["llm_attack_intent"]
        .value_counts()
        .items()
    }
    llm_pred_counts: dict[str, int] = {
        str(k): int(v)
        for k, v in llm_df["llm_classification"]
        .value_counts()
        .reindex(["phishing", "legitimate", "unknown"], fill_value=0)
        .items()
    }
    ml_pred_counts: dict[str, int] = {
        str(k): int(v)
        for k, v in ml_df["ml_prediction"]
        .value_counts()
        .reindex(["phishing", "legitimate"], fill_value=0)
        .items()
    }

    llm_raw = final_metrics.get("llm") or {}
    summary_metrics: dict[str, float] = {
        "LLM Accuracy": _safe_float(llm_raw.get("llm_accuracy") if isinstance(llm_raw, dict) else None),
        "LLM Recall": _safe_float(llm_raw.get("llm_recall") if isinstance(llm_raw, dict) else None),
        "LLM F1": _safe_float(llm_raw.get("llm_f1") if isinstance(llm_raw, dict) else None),
        "Incidents Found": float(len(incidents)),
    }

    colors = {"phishing": "#dc2626", "legitimate": "#059669", "unknown": "#64748b"}
    intent_colors: dict[str, str] = {}

    _save_json_summary(output_path.parent / "final_metrics_summary.json", final_metrics)

    html_text = f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Final Project Dashboard — LLM-Assisted Phishing Analysis</title>
  <style>
    :root {{ font-family: Arial, Helvetica, sans-serif; background: #f8fafc; color: #0f172a; }}
    body {{ margin: 0; background: #f8fafc; }}
    header {{ padding: 28px 32px 18px; border-bottom: 1px solid #dbe3ef; background: #ffffff; }}
    h1 {{ margin: 0 0 6px; font-size: 26px; }}
    h2 {{ margin: 0 0 16px; font-size: 17px; }}
    p {{ margin: 0; color: #475569; line-height: 1.5; }}
    main {{ display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 18px; padding: 22px 32px 36px; }}
    .metrics {{ grid-column: 1 / -1; display: grid; grid-template-columns: repeat(4, minmax(120px, 1fr)); gap: 14px; }}
    .metric-card, .panel {{ background: #ffffff; border: 1px solid #dbe3ef; border-radius: 8px; box-shadow: 0 1px 2px rgba(15,23,42,0.04); }}
    .metric-card {{ padding: 16px; }}
    .metric-label {{ color: #64748b; font-size: 13px; margin-bottom: 8px; }}
    .metric-value {{ font-size: 28px; font-weight: 700; }}
    .panel {{ padding: 18px; }}
    .wide {{ grid-column: 1 / -1; }}
    .bar-row {{ display: grid; grid-template-columns: 180px 1fr 110px; align-items: center; gap: 12px; margin: 12px 0; }}
    .bar-label {{ font-weight: 600; font-size: 13px; }}
    .bar-track {{ height: 18px; overflow: hidden; border-radius: 5px; background: #e2e8f0; }}
    .bar-fill {{ height: 100%; min-width: 2px; }}
    .bar-value {{ color: #475569; text-align: right; font-size: 13px; }}
    table {{ width: 100%; border-collapse: collapse; font-size: 14px; }}
    th, td {{ padding: 10px; border-bottom: 1px solid #e2e8f0; text-align: left; vertical-align: top; }}
    th {{ color: #334155; background: #f8fafc; font-weight: 700; }}
  </style>
</head>
<body>
  <header>
    <h1>Final Project Dashboard — LLM-Assisted Phishing Incident Timeline Reconstruction</h1>
    <p>Comparing Rule-based, ML (TF-IDF + LR), and LLM (Claude Haiku) on {_safe_int(final_metrics.get('test_set_size'))}-email test set. LLM analyzed all {len(llm_df)} emails for incident reconstruction.</p>
  </header>
  <main>
    <section class="metrics">
      {_metric_cards(summary_metrics, len(llm_df))}
    </section>
    {_three_method_table(final_metrics)}
    {_bar_chart("LLM Prediction Distribution (500 emails)", llm_pred_counts, colors)}
    {_bar_chart("ML Prediction Distribution (test set)", ml_pred_counts, colors)}
    {_bar_chart("Phishing Attack Intent Distribution", intent_counts, intent_colors)}
    {_incident_table(incidents)}
  </main>
</body>
</html>
"""
    output_path.write_text(html_text, encoding="utf-8")
    return output_path
