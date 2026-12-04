# Artifact verification — 2026-12-04

The supplied Drug_Safety_GitHub_Remaining_Files.zip contains 15 files (65,689,141 uncompressed bytes). ZIP CRC test passed; all 14 entries in the supplied SHA-256 manifest matched the original bytes. All three notebooks parse as JSON and contain no saved error outputs; they were not executed during this audit. Model exports were not deserialized or evaluated.

| File | Rows | Observed feature/report years | Missing values | Duplicate year/drug/reaction keys |
|---|---:|---|---:|---:|
| datasets/training_data.csv | 120000 | 2012–2023 (10000 per year) | 0 | 0 |
| datasets/testing_data.csv | 100000 | 2024 | 0 | 0 |
| review_queue.csv | 100000 | 2025 | 0 | 0 |

The repository historical_coverage_report.csv shows zero analytical records for 2004–2011, available records for 2012–2025, and partial 2026. The acquisition manifest lists 91 successful quarters, but acquisition success is not proof of analytical coverage. Existing README additionally identifies incomplete 2012 coverage. The repair notebook contains code for reconstruction but the supplied archive does not contain corrected historical results. Do not claim complete 2004–2026 analytical coverage until the repair is executed and its outputs are validated; do not mix corrected counts with original metrics.

The existing Streamlit app.py reads precomputed results and does not train or load the joblib models. It needs review_queue.csv at the repository root for interactive signal exploration. Existing app.py, requirements.txt, and source result files should be preserved. This audit is not a clinical validation or a live deployment verification.
