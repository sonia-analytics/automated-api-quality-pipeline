# Automated API Data Integration & Quality Pipeline

**Author:** Sonia Mannepul **Context:** B.S. in Computer Science Capstone / Portfolio Project  
**Institution:** Alvernia University (Reading, PA)  
**Timeline:** August 2019 – May 2023  

End-to-end Python and SQLite data pipeline built as a B.S. Computer Science capstone project. It integrates external financial API data, runs automated data quality checks, persists records to SQLite, and presents results through an interactive Streamlit dashboard.

## Architecture & Data Flow
1. **Ingestion (`src/ingest.py`)**: Pulls external financial market snapshots with request timeouts, normalizes timestamps, and upserts curated records into SQLite.
2. **Quality Gate (`src/quality_checks.py`)**: Validates required columns, nulls, duplicate `(symbol, timestamp)` keys, and non-positive prices before committing writes; records pass/fail audit runs.
3. **Storage (`data/pipeline.db`)**: SQLite database storing `market_prices` time-series data and `quality_runs` execution logs.
4. **Dashboard (`app.py`)**: Interactive Streamlit application for inspecting snapshots, filtering symbols, viewing price trends, and auditing quality check history.

## Tech Stack
- **Languages & Data:** Python, SQL (SQLite), pandas
- **Integration & Validation:** `requests`, automated schema/null/duplicate/range assertions, `pytest`
- **Visualization & Tooling:** Streamlit, Jupyter Notebook, Git / GitHub

## Repository Structure
```text
automated-api-quality-pipeline/
├── README.md
├── requirements.txt
├── .gitignore
├── data/
│   └── pipeline.db
├── src/
│   ├── __init__.py
│   ├── ingest.py
│   ├── quality_checks.py
│   └── report.py
├── notebooks/
│   └── exploration.ipynb
└── app.py
Quickstart
Bash
git clone [https://github.com/](https://github.com/)<your-username>/automated-api-quality-pipeline.git
cd automated-api-quality-pipeline
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python -m src.ingest
streamlit run app.py

Key Highlights
Enforced automated data-quality gates prior to persistence to prevent corrupt or duplicate records from reaching reporting tables.

Tracked pipeline run health () alongside market snapshots for reproducible debugging and auditing.quality_runs

Packaged the workflow with a lightweight Streamlit dashboard for portfolio demonstrations.
