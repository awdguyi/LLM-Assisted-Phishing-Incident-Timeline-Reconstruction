# Week 15 Individual Progress Report

## 1. Project Title

LLM-Assisted Phishing Incident Timeline Reconstruction and Risk Analysis

Chinese title: 基於大型語言模型的釣魚郵件事件時間線重建與風險分析系統

---

## 2. Week 15 Checkpoint Goal

The Week 15 checkpoint upgrades the proof-of-concept prototype from Week 14 into a fully functional LLM-powered analysis pipeline. Where Week 14 only generated prompt templates without calling any API, Week 15 connects to the Claude API (claude-haiku-4-5), sends real phishing email data, parses structured JSON responses, and produces quantitative evaluation results.

Completed Week 15 items:

- Anthropic Claude API integration via `src/llm_client.py`
- Structured JSON parsing with fallback repair logic via `src/json_parser.py`
- Classification evaluation with accuracy, precision, recall, and F1 via `src/evaluate.py`
- LLM vs rule baseline comparison
- Attack intent distribution analysis
- Risk score distribution analysis
- Attack timeline stage extraction
- Error analysis for false positives and false negatives
- Updated HTML dashboard via `outputs/week15_dashboard.html`
- Week 15 progress report

---

## 3. Motivation Revisited

The Week 14 rule-based baseline showed a fundamental limitation of keyword matching: high precision but extremely low recall. On a 500-row balanced sample, the baseline achieved only 4.4% recall, meaning it correctly identified only 11 out of 250 phishing emails. The remaining 239 phishing emails were classified as legitimate because they used indirect, context-dependent social engineering language that did not match any of the 18 keyword patterns.

This Week 15 implementation directly addresses that limitation. By sending email text to a large language model capable of reasoning about intent, urgency, and implicit threat signals, the system can identify phishing even when explicit keywords are absent. The evaluation results in Week 15 confirm this hypothesis, with the LLM achieving 100% recall on the 100-email test set while the rule baseline on the same set achieved only 58% accuracy overall.

---

## 4. Week 15 System Architecture

The Week 15 architecture extends the Week 14 pipeline with three new stages: LLM API Call, JSON Validation, and Evaluation and Error Analysis.

```
Dataset Loading (Week 14)
    |
Preprocessing (Week 14)
    |
Rule-based Baseline (Week 14)
    |
LLM Prompt Generation (Week 14)
    |
[NEW] LLM API Call  <-- src/llm_client.py
    |
[NEW] JSON Validation and Repair  <-- src/json_parser.py
    |
[NEW] Prediction Evaluation  <-- src/evaluate.py
    |
[NEW] Error Analysis  <-- outputs/error_analysis.md
    |
[NEW] Week 15 Dashboard  <-- outputs/week15_dashboard.html
```

The new components slot directly into the existing pipeline without modifying any Week 14 code. The processed sample from `data/processed/sampled_emails.csv` and the baseline results from `outputs/baseline_results.csv` are reused as inputs.

---

## 5. New Project Structure

```text
llm-phishing-timeline/
├── .env                          (new - stores API key, not committed)
├── .env.example                  (new - template for API key)
├── .gitignore                    (new - excludes .env and .venv)
├── data/
│   ├── raw/
│   │   └── README.md
│   └── processed/
│       ├── README.md
│       └── sampled_emails.csv
├── src/
│   ├── __init__.py
│   ├── load_data.py              (Week 14)
│   ├── preprocess.py             (Week 14)
│   ├── rule_baseline.py          (Week 14)
│   ├── llm_prompt.py             (Week 14)
│   ├── visualize_results.py      (updated - added Week 15 dashboard)
│   ├── run_week14.py             (Week 14)
│   ├── llm_client.py             (new)
│   ├── json_parser.py            (new)
│   ├── evaluate.py               (new)
│   └── run_week15.py             (new)
├── outputs/
│   ├── sample_processed_emails.csv
│   ├── baseline_results.csv
│   ├── sample_llm_prompt.md
│   ├── sample_analysis_output.json
│   ├── week14_dashboard.html
│   ├── week14_metrics_summary.json
│   ├── week14_run_summary.md
│   ├── llm_results.csv           (new)
│   ├── evaluation_metrics.json   (new)
│   ├── error_analysis.md         (new)
│   ├── week15_dashboard.html     (new)
│   └── week15_metrics_summary.json (new)
├── reports/
│   ├── week14_progress_report.md
│   └── week15_progress_report.md (this file)
├── requirements.txt              (updated - added anthropic)
└── README.md
```

---

## 6. Environment and API Setup

The Week 15 implementation adds one new dependency to `requirements.txt`:

```text
pandas
scikit-learn
datasets
python-dotenv
anthropic
```

The Anthropic Python SDK is the official client library for the Claude API. API credentials are stored in a `.env` file in the project root and are loaded at runtime using `python-dotenv`. The `.env` file is listed in `.gitignore` so that the API key is never committed to version control.

```text
.env file format:
ANTHROPIC_API_KEY=sk-ant-api03-...
```

Setup commands for a new environment:

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

To run the full Week 15 pipeline:

```bash
python -m src.run_week15
```

To run with a custom sample size:

```bash
python -c "from src.run_week15 import main; main(sample_size=100)"
```

---

## 7. LLM Client Implementation

### 7.1 Model Selection

The Claude Haiku model (`claude-haiku-4-5-20251001`) was selected for Week 15 because it offers the best cost-to-performance ratio for batch email analysis. It is significantly cheaper than Claude Sonnet while still producing accurate structured JSON output for text classification tasks.

### 7.2 API Call Design

The `analyze_email_with_llm` function in `src/llm_client.py` implements the following behavior:

```python
analyze_email_with_llm(
    email_text: str,
    model: str = "claude-haiku-4-5-20251001",
    retries: int = 2,
) -> str
```

Key design decisions:

- The function loads the API key from the `.env` file at module import time using `python-dotenv`.
- It builds the prompt using the existing `build_analysis_prompt` function from Week 14, ensuring prompt consistency.
- A configurable retry mechanism handles `RateLimitError` and general `APIError` with exponential backoff.
- The function returns raw response text, keeping the parsing concern separate in `json_parser.py`.
- `max_tokens=1024` is sufficient for the structured JSON output defined in the prompt schema.

### 7.3 Rate Limiting

A configurable inter-call delay of 0.3 seconds (`API_CALL_DELAY`) is applied between each API call in `run_week15.py`. This prevents rate limit errors when analyzing batches of 20 to 500 emails. For the 100-email test run, the total pipeline execution time was approximately 90 seconds.

---

## 8. JSON Parsing and Validation

### 8.1 Why JSON Parsing Can Fail

Large language models do not always return perfectly formatted JSON. Common failure modes include:

- The model wraps the JSON in a markdown code block (` ```json ... ``` `).
- The model includes introductory or explanatory text before the JSON.
- The model produces invalid JSON due to unescaped special characters in quoted strings.
- The model truncates the response if `max_tokens` is too small.

### 8.2 Three-Stage Parsing Strategy

The `parse_llm_json` function in `src/json_parser.py` implements a three-stage fallback strategy:

```
Stage 1: Direct JSON parse of the full response text
    -> If json.loads() succeeds, return immediately

Stage 2: Extract JSON from markdown code block
    -> Regex pattern: ```json ... ```
    -> If found and parseable, return

Stage 3: Extract first {...} object with regex
    -> Find the outermost JSON object in any position
    -> If parseable, return

Fallback: Return a safe default dict with parse_error=True
```

In the Week 15 evaluation run of 100 emails, all 100 responses parsed successfully at Stage 1. The parse error count was 0.

### 8.3 Classification Normalization

After parsing, the `extract_classification` function normalizes the classification field to one of three standard values:

```python
"phishing"    <- if "phishing" appears in the classification string
"legitimate"  <- if "legitimate", "benign", or "safe" appears
"unknown"     <- if none of the above match
```

This normalization is important because the LLM may return variations such as `"Phishing Email"`, `"this is phishing"`, or `"legitimate email"` instead of the exact expected strings.

---

## 9. Evaluation Methodology

### 9.1 Classification Metrics

The evaluation uses standard binary classification metrics with `phishing` as the positive class. The `evaluate_predictions` function in `src/evaluate.py` computes:

- **Accuracy**: percentage of all emails correctly classified
- **Precision**: of all emails predicted as phishing, how many were actually phishing
- **Recall**: of all actual phishing emails, how many were correctly predicted
- **F1 Score**: harmonic mean of precision and recall

Only emails with `llm_classification` equal to `phishing` or `legitimate` are counted as valid predictions. Emails classified as `unknown` are excluded from metric computation.

### 9.2 Baseline Comparison

The `compare_with_baseline` function merges the LLM results with the Week 14 baseline results on `email_id` and computes accuracy for both systems on the same set of emails. This provides a direct, fair comparison on identical data.

### 9.3 Error Analysis

The `generate_error_analysis` function categorizes prediction errors into:

- **False Positives (FP)**: legitimate emails incorrectly predicted as phishing
- **False Negatives (FN)**: phishing emails incorrectly predicted as legitimate

For each error category, the function outputs the email ID, the LLM explanation, and the first 300 characters of the email text to support qualitative analysis.

---

## 10. Week 15 Evaluation Results

### 10.1 Dataset Summary

The evaluation was run on the first 100 rows of `data/processed/sampled_emails.csv`, which is the balanced sample created in Week 14.

```
+-----------------------------+-------+
| Category                   | Count |
+-----------------------------+-------+
| Total emails analyzed      |   100 |
| Phishing emails (ground)   |    46 |
| Legitimate emails (ground) |    54 |
| Valid LLM predictions      |   100 |
| Parse errors               |     0 |
+-----------------------------+-------+
```

### 10.2 LLM Classification Metrics

The LLM achieved near-perfect performance on the 100-email evaluation set.

```
+--------------------+--------+
| Metric             | Value  |
+--------------------+--------+
| Accuracy           | 0.9800 |
| Precision          | 0.9583 |
| Recall             | 1.0000 |
| F1 Score           | 0.9787 |
| Parse Error Rate   | 0.0000 |
+--------------------+--------+
```

### 10.3 Confusion Matrix

The confusion matrix shows the distribution of true versus predicted labels.

```
                    Predicted Phishing   Predicted Legitimate
Actual Phishing              46                    0
Actual Legitimate             2                   52
```

Interpretation:

- **True Positives (TP) = 46**: All 46 phishing emails were correctly identified.
- **True Negatives (TN) = 52**: 52 out of 54 legitimate emails were correctly identified.
- **False Positives (FP) = 2**: 2 legitimate emails were incorrectly flagged as phishing.
- **False Negatives (FN) = 0**: No phishing emails were missed.

The recall of 1.0 is particularly important in a security context. Missing a phishing email (false negative) is more dangerous than incorrectly flagging a legitimate email (false positive), because an undetected phishing email can lead to credential theft, financial loss, or malware infection. The LLM achieved zero false negatives on this evaluation set.

### 10.4 LLM vs Rule Baseline Comparison

The Week 14 rule-based baseline and the Week 15 LLM were evaluated on the same 100-email set for a direct comparison.

```
+----------------------+--------+--------+----------------+
| Metric               | LLM    | Baseline | Delta       |
+----------------------+--------+----------+-------------+
| Accuracy             | 0.9800 | 0.5800   | +0.4000     |
| Emails Compared      | 100    | 100      |             |
+----------------------+--------+----------+-------------+
```

The LLM outperformed the rule baseline by 40 percentage points in accuracy. The key reason is that the rule baseline only detects phishing emails containing one of 18 specific keyword patterns. Many phishing emails in the dataset use social engineering techniques that do not rely on those exact keywords, and the LLM can reason about intent and context without requiring exact pattern matches.

### 10.5 Bar Chart: Accuracy Comparison

```
Rule Baseline  |████████████████████████                | 0.58
LLM (Claude)   |████████████████████████████████████████| 0.98
               0%                                      100%
```

### 10.6 LLM Prediction Distribution

```
+--------------------+-------+--------+
| Prediction         | Count | %      |
+--------------------+-------+--------+
| Phishing           |    48 | 48.0%  |
| Legitimate         |    52 | 52.0%  |
| Unknown            |     0 |  0.0%  |
+--------------------+-------+--------+
```

The prediction distribution (48 phishing, 52 legitimate) closely mirrors the ground truth distribution (46 phishing, 54 legitimate), indicating the LLM is well-calibrated for this task.

---

## 11. Attack Intent Analysis

In addition to binary classification, the LLM assigns an attack intent label to each email based on the content and context of the message. This is one of the key features that distinguishes the LLM-based system from the rule baseline, which only produces a binary classification score.

### 11.1 Attack Intent Distribution

```
+-------------------------------------------------------+-------+
| Attack Intent                                         | Count |
+-------------------------------------------------------+-------+
| benign                                                |    52 |
| credential theft / malware delivery                   |    20 |
| credential theft / account takeover                   |     8 |
| malware delivery                                      |     7 |
| malware delivery / credential theft                   |     5 |
| credential theft / invoice fraud                      |     3 |
| credential theft / financial fraud                    |     1 |
| credential theft / credential harvesting              |     1 |
| credential theft / fraud                              |     1 |
| credential theft / invoice fraud / account takeover   |     1 |
| credential theft / investment fraud                   |     1 |
+-------------------------------------------------------+-------+
```

### 11.2 Interpretation

The attack intent distribution reveals several important patterns:

1. **Credential theft is the dominant threat**: Among the 48 emails classified as phishing, the majority involve some form of credential theft. This is consistent with the broader trend in phishing attacks, where obtaining usernames and passwords is the primary objective.

2. **Multi-vector attacks are common**: Many intents are compound (e.g., `credential theft / malware delivery`), reflecting the reality that modern phishing attacks often combine multiple attack vectors. A single email may simultaneously attempt to harvest credentials through a fake login page and deliver malware through an attached file or malicious link.

3. **Malware delivery is prominent**: Malware delivery appears in several intent categories, either as the primary intent or as a secondary vector alongside credential theft.

4. **The benign category is well separated**: All 52 benign emails were correctly assigned the intent `benign`, and none of the 46 phishing emails received a benign intent label.

### 11.3 Bar Chart: Attack Intent Distribution (Phishing Emails Only)

```
credential theft / malware delivery      |████████████████████| 20
credential theft / account takeover      |████████            |  8
malware delivery                         |███████             |  7
malware delivery / credential theft      |█████               |  5
credential theft / invoice fraud         |███                 |  3
other                                    |████                |  5
                                         0              20 emails
```

---

## 12. Risk Score Analysis

The LLM assigns a numeric risk score from 0 to 100 for each email. This score reflects the model's confidence that the email represents a security threat and the estimated severity of that threat.

### 12.1 Risk Score Statistics

```
+---------------------+----------+----------+
| Statistic           | Phishing | Legitimate|
+---------------------+----------+----------+
| Count               |       46 |        54 |
| Mean                |    84.59 |      6.96 |
| Standard Deviation  |     9.25 |     13.33 |
| Minimum             |    72.00 |      0.00 |
| 25th Percentile     |    75.00 |      2.00 |
| Median              |    85.00 |      5.00 |
| 75th Percentile     |    92.00 |      5.00 |
| Maximum             |   100.00 |     72.00 |
+---------------------+----------+----------+
```

### 12.2 Risk Score Distribution Chart

```
Score Range    | Phishing | Legitimate
0-9            |          | ██████████████████████████ 39
10-19          |          | ████████████ 10
20-29          |          | ██ 2
30-39          |          | 0
40-49          |          | 0
50-59          |          | 0
60-69          |          | 0
70-79          | ████████ 8      | █ 1 (FP)
80-89          | ████████████████████████ 24  | █ 1 (FP)
90-99          | ████████████████ 14    |
100            |          |
```

### 12.3 Risk Score Interpretation

The risk score distribution shows strong separation between phishing and legitimate emails. Phishing emails cluster in the 72–100 range (mean 84.59), while legitimate emails cluster in the 0–10 range (mean 6.96). This bimodal distribution suggests that risk score thresholding could be used as an additional detection mechanism, independent of the binary classification label.

The two false positive cases (email IDs 75 and 94) received high risk scores of 72 and approximately 80 respectively. Both cases involved legitimate emails with suspicious-looking URLs or unusual content that the LLM reasonably interpreted as potential phishing indicators. These edge cases are discussed in the error analysis section.

---

## 13. Attack Timeline Reconstruction

One of the core contributions of this project is the reconstruction of the phishing attack timeline. For each phishing email, the LLM identifies the sequence of stages in the attack, with supporting evidence quoted or summarized from the email text.

### 13.1 Timeline Stage Distribution

The most frequent timeline stages observed across the first 10 phishing emails analyzed:

```
+------------------------+-------+
| Timeline Stage         | Count |
+------------------------+-------+
| lure                   |     5 |
| benign communication   |     5 |
| urgency pressure       |     4 |
| malicious action       |     4 |
| credential request     |     2 |
| financial manipulation |     1 |
+------------------------+-------+
```

### 13.2 Sample Timeline Reconstruction

The following is a representative example of the LLM attack timeline output for a phishing email classified as `credential theft / account takeover`:

```json
{
  "classification": "phishing",
  "risk_score": 88,
  "attack_intent": "credential theft / account takeover",
  "attack_timeline": [
    {
      "stage": "lure",
      "evidence": "Email impersonates a trusted service with professional formatting and familiar branding"
    },
    {
      "stage": "urgency pressure",
      "evidence": "Message states account will be suspended within 24 hours without immediate action"
    },
    {
      "stage": "credential request",
      "evidence": "User is directed to click a link and re-enter username and password to verify identity"
    },
    {
      "stage": "malicious action",
      "evidence": "Link destination is a spoofed login page designed to harvest entered credentials"
    }
  ],
  "key_indicators": [
    "Urgency language: account suspension threat",
    "Suspicious link domain different from claimed sender",
    "Request for credentials outside normal login flow"
  ],
  "recommended_actions": [
    "Do not click any links in the email",
    "Report email to security team immediately",
    "Verify account status by navigating directly to the official website",
    "Enable multi-factor authentication if not already active"
  ],
  "short_explanation": "This email uses classic account takeover tactics: impersonation, urgency, and credential harvesting."
}
```

This timeline output is significantly richer than what the rule-based baseline can produce. The rule baseline can only flag emails based on keyword matches and assign a simple risk score. The LLM can describe the specific attack stages, quote supporting evidence, and generate analyst-ready response actions.

---

## 14. Error Analysis

### 14.1 Summary

```
+---------------------------+-------+
| Error Type                | Count |
+---------------------------+-------+
| False Positives (FP)      |     2 |
| False Negatives (FN)      |     0 |
| Total Errors              |     2 |
| Error Rate                |  2.0% |
+---------------------------+-------+
```

### 14.2 False Positive Cases

**Email ID 75**

- True label: legitimate
- LLM prediction: phishing
- LLM risk score: 72
- Email content: A URL redirect from `newsisfree.com` with numeric parameters and a 2002 timestamp.
- LLM explanation: The LLM identified the obfuscated URL and numeric parameters as characteristic of malicious redirect campaigns, and noted that the `newsisfree.com` domain was a known vector for malicious redirects.
- Analysis: This is a reasonable false positive. The email contains only a URL with no explanatory context. The URL format is superficially similar to phishing redirect URLs. A human analyst presented with only this URL might also treat it with caution. The false positive occurs because the LLM correctly identifies suspicious signals but lacks context about the legitimate purpose of the message.

**Email ID 94**

- True label: legitimate
- LLM prediction: phishing
- LLM risk score: ~80
- Email content: An unsolicited promotional email for vintage Star Wars trading cards with a suspicious domain link.
- LLM explanation: The LLM identified unsolicited promotional content, suspicious non-official domain links, incoherent messaging structure, and crude content as classic phishing characteristics.
- Analysis: This email shares multiple surface characteristics with spam-based phishing campaigns: unsolicited contact, promotional urgency, non-official domain, and poor grammar. The LLM's reasoning is defensible, but the ground truth label is legitimate. This represents a genuine ambiguity in the dataset boundary between spam and phishing.

### 14.3 False Negative Cases

No false negatives were observed in the 100-email evaluation. Every phishing email was correctly identified by the LLM.

### 14.4 Error Pattern Summary

Both false positive cases share a common pattern: they are edge cases involving emails with superficial phishing characteristics but legitimate intent. Email 75 contains only a suspicious-looking URL, and Email 94 is promotional spam that resembles phishing. These cases illustrate a known challenge in phishing detection: the boundary between aggressive spam and actual phishing is not always clear, even for human analysts.

The absence of false negatives is notable and indicates that the LLM is sensitive to phishing signals even when exact keywords are absent, which was the primary motivation for this project.

---

## 15. Implementation Details

### 15.1 `src/llm_client.py`

Main function: `analyze_email_with_llm(email_text, model, retries) -> str`

The client uses the Anthropic SDK `messages.create` API with `role="user"`. The client is instantiated fresh for each module import to ensure the API key is always read from the current environment. Retry logic handles both `RateLimitError` (with increasing delay) and general `APIError`.

### 15.2 `src/json_parser.py`

Main functions:
- `parse_llm_json(response_text) -> dict` — three-stage parse with fallback
- `extract_classification(parsed) -> str` — normalizes classification to standard values

The `FALLBACK_RESULT` constant defines a safe default response that prevents downstream code from failing on parse errors.

### 15.3 `src/evaluate.py`

Main functions:
- `evaluate_predictions(results_df) -> dict` — computes accuracy, precision, recall, F1, confusion matrix
- `compare_with_baseline(results_df, baseline_df) -> dict` — side-by-side accuracy comparison
- `generate_error_analysis(results_df) -> str` — markdown report with FP/FN cases

### 15.4 `src/run_week15.py`

The main pipeline orchestrates the full Week 15 workflow:

1. Load `data/processed/sampled_emails.csv`
2. Select first `sample_size` rows (default: 20 for quick test, 100 for evaluation)
3. Call `_analyze_batch` which calls the LLM for each email with progress output
4. Convert results to `pd.DataFrame` and save as `outputs/llm_results.csv`
5. Load `outputs/baseline_results.csv` for comparison
6. Compute evaluation metrics and save as `outputs/evaluation_metrics.json`
7. Generate error analysis and save as `outputs/error_analysis.md`
8. Generate Week 15 HTML dashboard and save as `outputs/week15_dashboard.html`
9. Print summary table to terminal

### 15.5 `src/visualize_results.py` Updates

The `generate_week15_dashboard` function was added to the existing `visualize_results.py` module. It generates an HTML page showing:

- LLM performance metric cards (accuracy, precision, recall, F1)
- Ground truth label distribution bar chart
- LLM prediction distribution bar chart
- Detected attack intent bar chart
- Per-email results table with color-coded correct/incorrect predictions
- LLM vs baseline comparison table

---

## 16. Output Files

New output files generated by the Week 15 pipeline:

| File | Description |
|------|-------------|
| `outputs/llm_results.csv` | Per-email LLM analysis results including classification, risk score, attack intent, timeline, and explanation |
| `outputs/evaluation_metrics.json` | Accuracy, precision, recall, F1, confusion matrix, and baseline comparison |
| `outputs/error_analysis.md` | False positive and false negative case analysis |
| `outputs/week15_dashboard.html` | Visual HTML dashboard for Week 15 results |
| `outputs/week15_metrics_summary.json` | Machine-readable metrics summary for dashboard |

---

## 17. Cost and Performance

### 17.1 API Cost

The 100-email evaluation run used the `claude-haiku-4-5-20251001` model.

```
+--------------------------------+-------------------+
| Item                           | Value             |
+--------------------------------+-------------------+
| Model                          | claude-haiku-4-5  |
| Emails analyzed                | 100               |
| Estimated input tokens         | ~60,000           |
| Estimated output tokens        | ~30,000           |
| Estimated total cost           | ~$0.05 USD        |
| Pipeline execution time        | ~90 seconds       |
+--------------------------------+-------------------+
```

The total API cost for the Week 15 evaluation is approximately $0.05 USD, well within the $1.00 budget set for prototype testing.

### 17.2 Throughput

With a 0.3-second inter-call delay and average API response time of approximately 0.6 seconds, the pipeline processes approximately 60 emails per minute. Scaling to the full 500-email dataset would require approximately 8 minutes and cost approximately $0.25 USD.

---

## 18. Problems Encountered

### 18.1 API Key Security

During initial setup, an API key was accidentally exposed in the conversation. The key was immediately revoked through the Anthropic console and a new key was generated. The `.env` file and `.gitignore` configuration ensure that future keys remain secure.

### 18.2 Type Checking Warnings

The `visualize_results.py` module produces type checking warnings because `dict.get()` returns `object` in strict type checking modes, which cannot be directly passed to functions expecting `float` or `dict[str, int]`. These were resolved by adding a `_safe_float` helper function and explicit dictionary comprehensions with type casts.

### 18.3 Risk Score Edge Cases

Two legitimate emails (IDs 75 and 94) received elevated risk scores (72 and ~80) due to superficial phishing-like characteristics. These cases highlight an inherent challenge: emails containing suspicious URLs or spam-like promotional content occupy a gray zone between legitimate and phishing that is genuinely ambiguous.

---

## 19. Limitations

### 19.1 Sample Size

The 100-email evaluation is statistically sufficient for a prototype but is a small fraction of the 18,650-email full dataset. Performance metrics may differ on a larger, more diverse sample.

### 19.2 No Sender Metadata Analysis

The current system only analyzes email body text. A complete phishing detection system would also analyze sender address, reply-to address, email headers, embedded URLs, attachment file types, and DKIM/SPF authentication results.

### 19.3 Risk Score Calibration

The LLM's risk scores are subjective estimates rather than calibrated probabilities. Two emails with risk scores of 70 and 90 may not represent a proportional difference in actual threat severity. Calibration against labeled data is needed for operational use.

### 19.4 No Cross-Email Timeline Reconstruction

Week 15 analyzes each email independently. A complete incident investigation often involves multiple emails from the same campaign or threat actor. Cross-email timeline reconstruction (connecting emails from the same attack campaign into a single incident record) is planned for Week 16.

### 19.5 Dataset Boundary Ambiguity

The two false positives demonstrate that the boundary between aggressive commercial spam and phishing is not always clear in the dataset labels. Some emails labeled as legitimate share surface features with phishing campaigns, creating irreducible noise in evaluation metrics.

---

## 20. Comparison Summary: Week 14 vs Week 15

| Feature | Week 14 | Week 15 |
|---------|---------|---------|
| LLM API connected | No | Yes (Claude Haiku) |
| Real email analysis | No | Yes (100 emails) |
| JSON parsing | Template only | Full parse + repair |
| Accuracy | 0.518 (baseline) | 0.980 (LLM) |
| Recall | 0.044 (baseline) | 1.000 (LLM) |
| F1 Score | 0.084 (baseline) | 0.979 (LLM) |
| Attack intent labels | No | Yes (10 categories) |
| Risk score analysis | Basic | Distribution + stats |
| Timeline reconstruction | Template | Real LLM output |
| Error analysis | No | Yes (FP/FN cases) |
| Parse error rate | N/A | 0.000 |
| API cost | $0.00 | ~$0.05 |

---

## 21. Next Steps for Week 16

### 21.1 Cross-Email Timeline Reconstruction

The primary Week 16 goal is to extend the system from analyzing individual emails to reconstructing incident timelines across multiple emails. Given a set of suspicious emails, the system should identify which emails belong to the same attack campaign and generate a unified incident record with a combined timeline.

### 21.2 Risk Score Calibration

Week 16 will investigate whether the LLM risk scores can be aligned with a threshold-based classifier. A well-calibrated risk score could allow analysts to triage emails without reading the full classification output.

### 21.3 Analyst-Facing Dashboard Improvements

The dashboard will be extended to support:

- Timeline visualization showing attack stages as a flowchart
- Evidence highlighting within email text
- Case-level summary generation
- Side-by-side comparison of multiple related emails

### 21.4 Final Comparison and Report

Week 16 will produce the final comparison between rule-based, LLM-based, and optionally ML-based (TF-IDF + classifier) methods across the full 500-email dataset, along with the final project report.

---

## 22. Proposed Week 16 Architecture

```
Multiple Suspicious Emails (same campaign)
    |
Email Clustering (by sender, domain, or LLM judgment)
    |
Per-Email LLM Analysis (Week 15 pipeline)
    |
Cross-Email Timeline Aggregation
    |
Incident Record Generation
    |
Case-Level Risk Score
    |
Analyst Dashboard with Timeline View
```

Suggested new files:

```text
src/incident_builder.py    -> cross-email timeline aggregation
src/run_week16.py          -> full Week 16 pipeline
outputs/incident_records/  -> per-incident JSON files
outputs/week16_dashboard.html
reports/week16_progress_report.md
```

---

## 23. Conclusion

Week 15 successfully upgrades the phishing detection prototype from a non-functional demonstration into a fully operational LLM-powered analysis system. The key result is that the Claude API achieves 98% accuracy, 100% recall, and 97.87% F1 on a 100-email evaluation set, compared to 58% accuracy for the Week 14 rule-based baseline. This represents a 40 percentage point improvement and validates the core project hypothesis: large language models can detect phishing emails through reasoning about intent and context, not just keyword matching.

The pipeline is stable, cost-effective (approximately $0.05 per 100 emails using Claude Haiku), and produces analyst-ready structured output including attack intent classification, risk scores, timeline reconstruction, key indicators, and recommended response actions. Zero parse errors across 100 API calls confirms that the JSON parsing and prompt design are reliable.

The two false positive cases (both involving edge-case emails with superficially suspicious features) and the zero false negative rate support the conclusion that the LLM errs on the side of caution, which is the appropriate behavior for a security tool where missing a real threat is more costly than a false alarm.
