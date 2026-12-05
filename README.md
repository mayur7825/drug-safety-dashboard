# AI-Based Drug Safety Signal Detection

Research prototype for prioritizing statistical drug–reaction reporting signals using Random Forest, XGBoost, and FDA FAERS/AEMS data.

## Experiment

- 91 quarterly archives acquired: 2004 Q1–2026 Q3.
- 19,676,561 eligible report-year records; 5,494,801 drug–reaction-year pairs; 3,776,323 statistical flags.
- Analytical coverage is 2012–2026 Q3, not the entire acquisition period. Historical parsing before 2012 remains unresolved, and 2012 coverage is incomplete.
- Temporal evaluation: 120,000 training rows, 100,000 testing rows; 2024 test features predict 2025 reporting flags.
- The 2025 queue contains 100,000 candidates selected by ROR lower bound.

| Metric | Random Forest | XGBoost |
|---|---:|---:|
| Accuracy | 0.76194 | 0.76224 |
| ROC-AUC | 0.84576 | 0.84650 |
| Average precision | 0.84642 | 0.84744 |
| F1 | 0.74556 | 0.75177 |
| Precision | 0.78792 | 0.77451 |
| Recall | 0.70753 | 0.73033 |

## Workflow

FDA archives → cleaning and report-level joins → ROR/PRR → temporal classification → review queue → Streamlit dashboard.

[Original Kaggle notebook](https://www.kaggle.com/code/mayur4373/drug-s-safety-new)

## Run the dashboard

Install dependencies with `pip install -r requirements.txt`, then run `streamlit run app.py`. For cloud deployment select this repository, branch main, and app.py on Streamlit Community Cloud. The app reads existing results; it does not download data or train models.

Place metrics.csv, trend.csv, review_queue.csv, signal_summary.csv and the optional PNG charts in the repository root. If review_queue.csv is absent, the app shows model metrics and trends but disables interactive signal exploration.

## Interpretation and limitations

Predictions estimate future statistical flags, not confirmed adverse reactions or drug-event causation. Spontaneous reporting data have reporting bias, confounding, incomplete records and no exposure denominators. Year-level deduplication is not global patient deduplication. The manifest records acquisition success, not verified analytical completeness. This prototype is for research and human review, not clinical decision-making. Historical coverage correction and independent external validation remain pending.

## Project artifacts

- [Historical coverage report](historical_coverage_report.csv)
- [Project summary](project_summary.json)
- [Artifact guide and expected directory layout](docs/ARTIFACT_GUIDE.md)
- [Streamlit deployment](https://drug-safety-dashboard-hwnfpjib2eqv3v4rq32sa5.streamlit.app/)

The additional datasets, original graphs, model exports, and notebooks are separate artifacts. The dashboard link is user-provided; live functionality is not yet independently verified.

## Responsive navigation and production verification

Use the Project Navigation dropdown in the main content on desktop, tablet and mobile. The production workflow checks the original artifact SHA-256 manifest, CSV rows and the live Streamlit health endpoint before running live browser tests. A sign-in redirect is reported as an access blocker, not a successful deployment. Synthetic QA data is used only in the separate local browser workflow if the real review queue is absent.
