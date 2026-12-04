# Artifact guide

The files in this project represent the existing experiment, not a corrected historical rerun.

## Dataset exports

| File | Rows | Purpose |
|---|---:|---|
| datasets/training_data.csv | 120,000 | Features from 2012–2023 and next-year binary target |
| datasets/testing_data.csv | 100,000 | 2024 features and 2025 binary target |
| review_queue.csv | 100,000 | Preselected aggregate candidates for statistical review |
| historical_coverage_report.csv | 23 | Annual reporting coverage, 2004–2026 |

The training and test exports contain aggregate drug–reaction–year rows, not individual case records. Features include contingency counts a–d, ROR, PRR, ROR lower confidence bound, and the current-year flag. The target denotes a subsequent statistical reporting flag. A zero count in 2004–2011 means missing analytical coverage, not absence of adverse reports. 2012 is incomplete, and 2026 contains only three quarters.

## Models and notebooks

The planned models directory holds the original Random Forest and XGBoost joblib exports. Only deserialize trusted model files in a compatible environment; Streamlit does not need these model files to display the saved results. The notebooks directory holds the original experiment, frontend-only notebook, and unexecuted historical repair notebook. The repair notebook is not evidence that historical data have been corrected.

## Visualizations and report

Keep the four PNG charts and review_queue.csv at the repository root for compatibility with app.py. The algorithm report belongs in report/. The PDF and editable DOCX document describe the original experiment. No raw FDA archive, database, credentials, or temporary logs are required.

## Research use

Neither statistical associations nor model predictions establish clinical risk, causation, or confirmed adverse reactions.
