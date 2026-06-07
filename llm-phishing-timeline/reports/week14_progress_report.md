# Week 14 Individual Progress Report

## 1. Project Title

LLM-Assisted Phishing Incident Timeline Reconstruction and Risk Analysis

Chinese title: 基於大型語言模型的釣魚郵件事件時間線重建與風險分析系統

## 2. Week 14 Checkpoint Goal

The Week 14 checkpoint focuses on building a working proof-of-concept pipeline instead of completing the final LLM-powered system. The purpose of this week is to show that the project can load phishing email data, normalize it into a consistent format, preprocess text, run a simple baseline detector, generate an initial LLM prompt template, and produce visible output files for later analysis.

Completed Week 14 items:

- VS Code project structure
- Dataset loading from local CSV or Hugging Face
- Email text preprocessing and balanced sampling
- Rule-based phishing baseline detector
- Initial LLM prompt template
- Sample analysis output
- HTML dashboard and metrics summary
- Week 14 progress report

## 3. Motivation

Phishing email attacks have evolved from simple malicious links into more complex social engineering and intent-based attacks. Modern phishing emails may include urgency pressure, fake business context, credential requests, payment instructions, invoice fraud, account takeover attempts, or malware delivery. These attacks are difficult to understand using only keyword matching because the risk often depends on the intent and sequence of actions implied by the message.

This project investigates how large language models can assist cybersecurity analysts by reconstructing the likely phishing incident timeline, identifying key evidence, assigning a risk score, and recommending response actions. The Week 14 prototype does not yet call a real LLM, but it prepares the dataset, baseline, and prompt structure needed for Week 15 and Week 16.

## 4. Course Connection

This project connects to several course topics:

- AI for Cybersecurity: applying AI/LLM techniques to email threat analysis
- LLM for Email Security: using language models to reason about intent and evidence
- Intent-based Detection: identifying credential theft, invoice fraud, malware delivery, and account takeover intent
- Incident Response: producing recommended actions for suspicious emails
- Timeline Reconstruction: breaking the attack into stages such as lure, urgency pressure, credential request, and malicious action
- Evaluation: comparing a simple baseline against future LLM-based detection

## 5. Dataset Description

The main dataset used in this prototype is:

- `zefang-liu/phishing-email-dataset`
- Source: Hugging Face
- Task type: English email phishing text classification
- Approximate size: 18,650 rows
- License: LGPL-3.0

The dataset contains email text and labels indicating phishing or legitimate email. Because dataset column names can vary across sources, the loader supports multiple possible text and label column names, including:

- Text columns: `Email Text`, `text`, `body`, `email`, `message`
- Label columns: `Email Type`, `label`, `type`, `class`, `category`

The auxiliary dataset `luongnv89/phishing-email` is used only as a reference for prompt and structured JSON output design. It is an instruction-following style dataset for email phishing detection and helps shape the future LLM response format.

## 6. System Architecture v1

The Week 14 system architecture is:

Dataset Loading -> Preprocessing -> Rule-based Baseline -> LLM Prompt Generation -> Visualization and Sample Outputs

Detailed flow:

1. `src/load_data.py` loads data from `data/raw/*.csv` if local files exist.
2. If no local CSV exists, it uses Hugging Face `load_dataset("zefang-liu/phishing-email-dataset")`.
3. The loader normalizes all data into three columns: `email_id`, `email_text`, and `label`.
4. `src/preprocess.py` cleans email text and creates a balanced 500-row sample.
5. `src/rule_baseline.py` runs a keyword-based phishing detector.
6. `src/llm_prompt.py` creates an initial structured prompt for future LLM analysis.
7. `src/visualize_results.py` generates an HTML dashboard and JSON metrics summary.
8. `src/run_week14.py` executes the full Week 14 pipeline.

## 7. Project Structure

```text
llm-phishing-timeline/
├── data/
│   ├── raw/
│   │   └── README.md
│   └── processed/
│       ├── README.md
│       └── sampled_emails.csv
├── src/
│   ├── __init__.py
│   ├── load_data.py
│   ├── preprocess.py
│   ├── rule_baseline.py
│   ├── llm_prompt.py
│   ├── visualize_results.py
│   └── run_week14.py
├── outputs/
│   ├── README.md
│   ├── sample_processed_emails.csv
│   ├── baseline_results.csv
│   ├── sample_llm_prompt.md
│   ├── sample_analysis_output.json
│   ├── week14_dashboard.html
│   ├── week14_metrics_summary.json
│   └── week14_run_summary.md
├── reports/
│   └── week14_progress_report.md
├── requirements.txt
└── README.md
```

## 8. Environment Setup

The prototype was developed in VS Code using a Python virtual environment. The required packages are listed in `requirements.txt`:

```text
pandas
scikit-learn
datasets
python-dotenv
```

Setup commands:

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python -m src.run_week14
```

Windows activation command:

```bash
.venv\Scripts\activate
```

## 9. Data Loading Implementation

The data loader supports two data sources:

- Local CSV files in `data/raw/`
- Hugging Face dataset fallback

The function implemented for this step is:

```python
load_email_dataset(source="auto") -> pd.DataFrame
```

Important behavior:

- Local CSV files are checked first.
- If no CSV exists, the Hugging Face dataset is loaded.
- Column names are automatically detected.
- Labels are normalized into `phishing` and `legitimate`.
- `Safe Email` is converted to `legitimate`.
- `Phishing Email` is converted to `phishing`.
- Empty or too-short email text rows are removed.
- The final dataframe always contains `email_id`, `email_text`, and `label`.

This design prevents the pipeline from breaking when the dataset source uses slightly different column names.

## 10. Data Preprocessing

The preprocessing stage cleans the email body while preserving readable text. Implemented functions:

```python
clean_email_text(text: str) -> str
create_sample_dataset(df: pd.DataFrame, sample_size=500) -> pd.DataFrame
```

Preprocessing steps:

- Remove excessive whitespace.
- Reduce long repeated symbols such as `!!!!!` or `-----`.
- Keep normal punctuation.
- Remove empty or very short emails.
- Keep only normalized labels: `phishing` and `legitimate`.
- Sample up to 500 rows.
- Balance phishing and legitimate examples as much as possible.
- Save the processed sample to `data/processed/sampled_emails.csv`.

For the current Week 14 run, the final sample contains:

```text
Total sampled rows: 500
Phishing emails: 250
Legitimate emails: 250
```

## 11. Rule-based Baseline Detector

The baseline detector is intentionally simple. It does not use machine learning. It uses a list of phishing-related keywords and patterns:

```text
urgent
verify
password
account suspended
click here
login
bank
invoice
payment
wire transfer
update your account
confirm your identity
security alert
unusual activity
limited time
immediate action
credentials
reset your password
```

Implemented functions:

```python
predict_rule_based(email_text: str) -> dict
run_baseline(df: pd.DataFrame) -> pd.DataFrame
```

Scoring rule:

```text
baseline_score = number of matched keywords * 10
maximum score = 100
if baseline_score >= 20 -> phishing
else -> legitimate
```

Output columns:

- `email_id`
- `email_text`
- `true_label`
- `baseline_prediction`
- `baseline_score`
- `matched_keywords`

This baseline is useful because it gives a transparent starting point for comparison. However, it is expected to miss many phishing emails because phishing intent can be expressed without exact keywords.

## 12. Initial LLM Prompt Design

The Week 14 prototype only generates the LLM prompt. It does not call OpenAI or any other LLM API. This avoids API key handling and keeps Week 14 focused on pipeline construction.

Implemented function:

```python
build_analysis_prompt(email_text: str) -> str
```

Prompt role:

```text
You are a cybersecurity analyst.
```

Prompt task:

```text
Analyze the email and return structured JSON.
```

Expected JSON schema:

```json
{
  "classification": "phishing or legitimate",
  "risk_score": 0,
  "attack_intent": "credential theft / invoice fraud / account takeover / malware delivery / benign / unknown",
  "attack_timeline": [
    {
      "stage": "lure / urgency pressure / credential request / malicious action / benign communication",
      "evidence": "quote or summarize evidence from email"
    }
  ],
  "key_indicators": [
    "indicator 1",
    "indicator 2"
  ],
  "recommended_actions": [
    "action 1",
    "action 2"
  ],
  "short_explanation": "brief explanation"
}
```

This schema is designed to support timeline reconstruction and risk analysis in Week 15 and Week 16.

## 13. Visualization and Metrics

To make the Week 14 output easier to understand, I added a local HTML dashboard:

- `outputs/week14_dashboard.html`

The dashboard shows:

- Dataset label distribution
- Rule baseline prediction distribution
- Accuracy, precision, recall, and F1
- Confusion matrix
- Top matched phishing keywords
- Highest scoring baseline examples

The metrics are also saved as:

- `outputs/week14_metrics_summary.json`

Current Week 14 metrics:

```text
Accuracy: 0.518
Precision: 0.8462
Recall: 0.044
F1: 0.0837
```

Confusion matrix:

```text
                 Predicted phishing   Predicted legitimate
Actual phishing                  11                    239
Actual legitimate                 2                    248
```

Prediction distribution:

```text
Predicted phishing: 13
Predicted legitimate: 487
```

Top matched keywords:

```text
click here: 54
bank: 18
payment: 8
limited time: 8
urgent: 7
verify: 5
password: 3
unusual activity: 1
login: 1
```

## 14. Result Interpretation

The baseline has high precision but very low recall.

High precision means that when the rule baseline predicts phishing, it is often correct. In the current run, 11 out of 13 predicted phishing emails are true phishing examples.

Low recall means that the baseline misses many phishing emails. In the current run, 239 phishing emails were incorrectly classified as legitimate. This happens because many phishing emails do not contain the exact keywords used by the baseline, or they use indirect social engineering language.

This result supports the motivation for using LLM-assisted analysis. A future LLM-based approach may be able to reason about intent, context, urgency, and attack steps even when exact keywords are missing.

## 15. Preliminary Outputs

Generated files:

- `data/processed/sampled_emails.csv`: cleaned and balanced 500-row dataset sample
- `outputs/sample_processed_emails.csv`: copy of the processed sample for reporting
- `outputs/baseline_results.csv`: rule baseline prediction results
- `outputs/sample_llm_prompt.md`: initial LLM prompt generated from a sample email
- `outputs/sample_analysis_output.json`: sample structured output based on baseline evidence
- `outputs/week14_dashboard.html`: visual dashboard for Week 14 results
- `outputs/week14_metrics_summary.json`: machine-readable metrics summary
- `outputs/week14_run_summary.md`: short run summary

## 16. How to View the Dashboard

Option 1: Open the HTML file directly in a browser:

```text
outputs/week14_dashboard.html
```

Option 2: Start a local preview server from the project folder:

```bash
python -m http.server 8000
```

Then open:

```text
http://localhost:8000/outputs/week14_dashboard.html
```

Option 3: Use a VS Code extension such as Live Preview or Live Server.

Important note: opening `week14_dashboard.html` directly in the VS Code text editor shows the HTML source code. To see the visual dashboard, the file must be opened in a browser or preview mode.

## 17. Main Program Workflow

The main command is:

```bash
python -m src.run_week14
```

The workflow executed by `run_week14.py` is:

1. Load dataset.
2. Clean and sample 500 rows.
3. Save `outputs/sample_processed_emails.csv`.
4. Run rule baseline.
5. Save `outputs/baseline_results.csv`.
6. Generate sample LLM prompt.
7. Save `outputs/sample_llm_prompt.md`.
8. Generate sample analysis JSON.
9. Save `outputs/sample_analysis_output.json`.
10. Generate dashboard and metrics summary.
11. Print output paths in the terminal.

## 18. Code Quality Notes

The Week 14 code follows these implementation requirements:

- Each Python file includes a module docstring.
- Functions include type hints.
- Output folders are created automatically when needed.
- No API key is hardcoded.
- No real LLM API is called.
- Dataset column names are detected flexibly.
- Errors are converted into clear messages when data loading fails.
- The pipeline can be run directly from the VS Code terminal.

## 19. Problems Encountered

Problems encountered during Week 14:

- Dataset column names are not guaranteed to be consistent.
- Email text contains noisy formatting and repeated symbols.
- Keyword matching can miss phishing emails that use indirect wording.
- Keyword matching can also produce false positives when benign emails contain terms like `click here` or `password`.
- The Week 14 prototype does not yet call a real LLM API.
- Opening an HTML file in VS Code shows source code unless it is opened through browser preview.

## 20. Limitations

The current prototype is useful as a baseline, but it has several limitations:

- It does not analyze sender metadata, URLs, attachments, or headers.
- It does not extract entities such as brands, bank names, domains, or requested actions.
- It does not use semantic similarity or embeddings.
- It does not enforce JSON parsing because no LLM API is connected yet.
- It does not compare LLM output with ground truth labels yet.
- The baseline threshold is simple and manually selected.

## 21. Next Steps for Week 15

Planned Week 15 work:

- Connect an actual LLM API.
- Store API keys in `.env` instead of source code.
- Send selected sample emails to the LLM using the Week 14 prompt.
- Enforce valid JSON parsing.
- Add retry or repair logic for invalid JSON responses.
- Compute accuracy, precision, recall, and F1 for LLM predictions.
- Compare LLM results against the rule-based baseline.
- Generate richer attack timeline reconstruction.
- Perform error analysis for false positives and false negatives.

## 22. Proposed Week 15 LLM Pipeline

Proposed architecture:

LLM Prompt Generation -> LLM API Call -> JSON Validation -> Parsed Analysis -> Evaluation -> Error Analysis

Suggested new files:

```text
src/llm_client.py
src/json_parser.py
src/evaluate.py
outputs/llm_results.csv
outputs/evaluation_metrics.json
outputs/error_analysis.md
```

Suggested Week 15 functions:

```python
analyze_email_with_llm(email_text: str) -> dict
parse_llm_json(response_text: str) -> dict
evaluate_predictions(results_df: pd.DataFrame) -> dict
```

## 23. Proposed Week 16 Direction

For Week 16, the project can focus on turning individual email analysis into a more complete phishing incident investigation system:

- Timeline reconstruction across multiple suspicious emails
- Risk scoring calibration
- Analyst-facing dashboard improvements
- Evidence highlighting
- Case-level summary generation
- Final report generation
- Comparison between rule-based, LLM-based, and possibly ML-based methods

## 24. Conclusion

The Week 14 prototype successfully establishes the project foundation. It loads and preprocesses phishing email data, creates a balanced sample, runs a transparent rule-based baseline, generates an LLM-ready prompt, and provides visual output through an HTML dashboard. The baseline results show that keyword matching has limited recall, which justifies the next step of using LLMs for intent-based phishing analysis and timeline reconstruction.
