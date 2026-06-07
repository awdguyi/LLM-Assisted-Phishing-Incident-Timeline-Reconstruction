# LLM-Assisted Phishing Incident Timeline Reconstruction and Risk Analysis

A three-stage phishing email analysis pipeline that compares a rule-based baseline, a TF-IDF + Logistic Regression ML baseline, and a Claude LLM system on a 500-email dataset. The LLM stage goes beyond binary classification to produce structured attack timelines, risk scores, and cross-email incident records.

## Project Overview

| Week | Deliverable | Key Result |
|------|-------------|------------|
| 14 | Data pipeline, rule baseline, LLM prompt template | Rule accuracy: 0.527, recall: 0.044 |
| 15 | Claude API integration, evaluation (n=100) | LLM accuracy: 0.980, recall: 1.000 |
| 16 | ML baseline, final 3-way comparison (n=150), incident reconstruction | ML acc: 0.920, LLM acc: 0.913, 13 incidents |

## Final Results

```
Method                Accuracy   Precision   Recall      F1
Rule Baseline           0.5267          —        —        —
ML (TF-IDF + LR)        0.9200     0.8933   0.9437   0.9178
LLM (Claude Haiku)      0.9133     0.9265   0.8873   0.9065
```

13 attack campaign incident records reconstructed from 243 phishing emails across the full 500-email dataset.

## Setup

```bash
python -m venv .venv
source .venv/bin/activate       # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

Create a `.env` file in the project root with your Anthropic API key:

```
ANTHROPIC_API_KEY=sk-ant-api03-...
```

No API key is needed for Week 14. Weeks 15 and 16 require a valid key.

## How to Run

### Week 14 — Data pipeline and rule baseline (no API key required)

```bash
python -m src.run_week14
```

Outputs: `data/processed/sampled_emails.csv`, `outputs/baseline_results.csv`, `outputs/week14_dashboard.html`

### Week 15 — LLM analysis on 100 emails (~2 min, ~$0.05)

```bash
python -m src.run_week15
```

Outputs: `outputs/llm_results.csv`, `outputs/evaluation_metrics.json`, `outputs/week15_dashboard.html`

To change sample size:

```bash
python -c "from src.run_week15 import main; main(sample_size=50)"
```

### Final pipeline — ML + Rule + LLM on 500 emails (~28 min, ~$0.25)

```bash
python -m src.run_final
```

Outputs:

| File | Description |
|------|-------------|
| `outputs/final_ml_results.csv` | ML predictions on 150-email test set |
| `outputs/final_rule_results.csv` | Rule predictions on 150-email test set |
| `outputs/final_llm_results.csv` | LLM analysis for all 500 emails |
| `outputs/incident_records.json` | 13 attack campaign records |
| `outputs/final_evaluation_metrics.json` | Accuracy / precision / recall / F1 for all three methods |
| `outputs/final_error_analysis.md` | False positive and false negative cases |
| `outputs/final_dashboard.html` | Final interactive HTML report |

## Project Structure

```
llm-phishing-timeline/
├── .env                        API key (not committed)
├── .env.example                API key template
├── requirements.txt
├── data/
│   ├── raw/                    Place local CSV files here (optional)
│   └── processed/
│       └── sampled_emails.csv  500-email balanced sample
├── src/
│   ├── load_data.py            Dataset loading (HuggingFace or local CSV)
│   ├── preprocess.py           Text cleaning and label normalization
│   ├── rule_baseline.py        18-keyword rule-based detector
│   ├── llm_prompt.py           Structured JSON prompt builder
│   ├── llm_client.py           Anthropic API client with retry logic
│   ├── json_parser.py          3-stage JSON parse with fallback
│   ├── evaluate.py             Accuracy / precision / recall / F1
│   ├── ml_baseline.py          TF-IDF + Logistic Regression baseline
│   ├── incident_builder.py     Cross-email attack campaign grouping
│   ├── visualize_results.py    HTML dashboard generation
│   ├── run_week14.py           Week 14 pipeline entry point
│   ├── run_week15.py           Week 15 pipeline entry point
│   └── run_final.py            Final pipeline entry point
├── outputs/                    All generated result files
└── reports/
    ├── week14_progress_report.md
    ├── week15_progress_report.md
    └── week16_progress_report.md
```

## Dataset

Main dataset: [zefang-liu/phishing-email-dataset](https://huggingface.co/datasets/zefang-liu/phishing-email-dataset)

The loader checks `data/raw/` for a local CSV first. If none is found it downloads from Hugging Face automatically. No manual download is required.

## Reproducibility

See `outputs/reproducibility_summary.md` for full details on dataset split, model settings, API call counts, parse error rate, cost, and expected output files.

## Troubleshooting

| Problem | Solution |
|---------|----------|
| `ANTHROPIC_API_KEY not set` | Create `.env` with your key, or run `export ANTHROPIC_API_KEY=sk-ant-...` |
| `ModuleNotFoundError` | Run `pip install -r requirements.txt` inside the activated venv |
| `datasets not found` | Same as above; `datasets` is listed in `requirements.txt` |
| Dataset download fails | Place a local CSV in `data/raw/` and re-run; the loader uses it automatically |
| Rate limit errors | Increase `API_CALL_DELAY` in `run_final.py` (default: 0.3 seconds) |
| `sampled_emails.csv` not found when running Week 15 or Final | Run `python -m src.run_week14` first to generate the processed dataset |
