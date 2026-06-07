"""Build incident records by grouping phishing emails from LLM analysis."""

from __future__ import annotations

import json
from collections import defaultdict

import pandas as pd


def normalize_intent_label(intent: str) -> str:
    """Canonicalize an attack intent label by sorting its components alphabetically.

    This merges labels that describe the same intent in different word order,
    e.g. 'credential theft / malware delivery' and 'malware delivery / credential theft'
    both become 'credential theft / malware delivery'.
    """
    parts = [p.strip() for p in intent.split("/")]
    return " / ".join(sorted(parts))


def build_incident_records(llm_results_df: pd.DataFrame) -> list[dict[str, object]]:
    """Group phishing emails by attack intent and produce one incident record per group."""
    phishing_df = llm_results_df[
        llm_results_df["llm_classification"] == "phishing"
    ].copy()

    groups: dict[str, list[object]] = defaultdict(list)
    for row in phishing_df.itertuples(index=False):
        intent = normalize_intent_label(str(row.llm_attack_intent))
        groups[intent].append(row)

    incidents: list[dict[str, object]] = []
    for idx, (intent, rows) in enumerate(groups.items(), start=1):
        all_stages: list[dict[str, str]] = []
        all_indicators: list[str] = []
        risk_scores: list[float] = []

        for row in rows:
            try:
                stages = json.loads(str(row.llm_attack_timeline))
                if isinstance(stages, list):
                    all_stages.extend(stages)
            except (json.JSONDecodeError, TypeError):
                pass

            try:
                indicators = json.loads(str(row.llm_key_indicators))
                if isinstance(indicators, list):
                    all_indicators.extend(str(i) for i in indicators)
            except (json.JSONDecodeError, TypeError):
                pass

            try:
                risk_scores.append(float(row.llm_risk_score))
            except (TypeError, ValueError):
                pass

        incidents.append(
            {
                "incident_id": f"INC-{idx:03d}",
                "attack_intent": intent,
                "email_count": len(rows),
                "email_ids": [int(r.email_id) for r in rows],
                "avg_risk_score": round(sum(risk_scores) / len(risk_scores), 1) if risk_scores else 0.0,
                "max_risk_score": float(max(risk_scores)) if risk_scores else 0.0,
                "combined_timeline": _deduplicate_stages(all_stages),
                "top_indicators": list(dict.fromkeys(all_indicators))[:10],
            }
        )

    incidents.sort(key=lambda x: int(x["email_count"]), reverse=True)
    return incidents


def _deduplicate_stages(stages: list[dict[str, str]]) -> list[dict[str, str]]:
    """Remove duplicate timeline stages, keeping the first evidence for each stage name."""
    seen: dict[str, dict[str, str]] = {}
    for stage in stages:
        name = stage.get("stage", "")
        if name and name not in seen:
            seen[name] = stage
    return list(seen.values())


def summarize_incidents(incidents: list[dict[str, object]]) -> str:
    """Return a plain-text summary table of all incident records."""
    lines = [
        "Incident Summary",
        "-" * 70,
        f"{'ID':<10} {'Attack Intent':<45} {'Emails':>6} {'Avg Risk':>8}",
        "-" * 70,
    ]
    for inc in incidents:
        lines.append(
            f"{str(inc['incident_id']):<10} "
            f"{str(inc['attack_intent'])[:44]:<45} "
            f"{int(inc['email_count']):>6} "
            f"{float(inc['avg_risk_score']):>8.1f}"
        )
    lines.append("-" * 70)
    return "\n".join(lines)
