# Reproducibility Summary

## Dataset

| Item | Value |
|------|-------|
| Source | Hugging Face: `zefang-liu/phishing-email-dataset` |
| Local path | `data/processed/sampled_emails.csv` |
| Total emails | 500 (balanced: 250 phishing, 250 legitimate) |
| Sampling method | First 500 rows of the balanced dataset |

## Train / Test Split

| Split | Size | Phishing | Legitimate |
|-------|------|----------|------------|
| Train | 350 | 175 | 175 |
| Test | 150 | 75 | 75 |
| Full (LLM incident analysis) | 500 | 250 | 250 |

## Model Settings

| Item | Value |
|------|-------|
| LLM model | `claude-haiku-4-5-20251001` |
| LLM max_tokens | 1024 |
| LLM API call delay | 0.3 seconds between calls |
| LLM retries on error | 2 |
| ML model | TF-IDF + Logistic Regression (`sklearn`) |
| TF-IDF max_features | 5000 |
| TF-IDF ngram_range | (1, 2) |
| Logistic Regression C | 1.0 |
| Random seed | 42 |

## Run Results

| Item | Value |
|------|-------|
| Total LLM API calls | 500 |
| Parse errors | 1 (0.2%) |
| LLM Accuracy (test set, n=150) | 0.9133 |
| LLM Precision | 0.9265 |
| LLM Recall | 0.8873 |
| LLM F1 | 0.9065 |
| ML Accuracy (test set, n=150) | 0.9200 |
| ML Precision | 0.8933 |
| ML Recall | 0.9437 |
| ML F1 | 0.9178 |
| Rule Baseline Accuracy (test set) | 0.5267 |
| LLM phishing identified (all 500) | 243 |
| Incidents reconstructed | 13 |
| Estimated API cost | ~$0.25 USD |
| Pipeline execution time | ~28 minutes |

## Output Files

| File | Description |
|------|-------------|
| `outputs/final_ml_results.csv` | ML predictions on 150-email test set |
| `outputs/final_rule_results.csv` | Rule baseline predictions on 150-email test set |
| `outputs/final_llm_results.csv` | LLM analysis results for all 500 emails |
| `outputs/incident_records.json` | 13 attack campaign incident records |
| `outputs/final_evaluation_metrics.json` | All evaluation metrics (Rule / ML / LLM) |
| `outputs/final_error_analysis.md` | False positive and false negative case analysis |
| `outputs/final_dashboard.html` | Final interactive HTML dashboard |

## How to Reproduce

```bash
# 1. Set up environment
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt

# 2. Add API key
echo "ANTHROPIC_API_KEY=sk-ant-..." > .env

# 3. Run Week 14 (data pipeline, rule baseline)
python -m src.run_week14

# 4. Run Week 15 (LLM on 100 emails, evaluation)
python -m src.run_week15

# 5. Run final pipeline (ML + Rule + LLM on 500 emails, incident reconstruction)
python -m src.run_final
```

> **Note**: Step 5 calls the Claude Haiku API 500 times. Expected runtime: ~28 minutes. Expected cost: ~$0.25 USD.
