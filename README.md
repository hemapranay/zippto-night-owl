# Zippto Night Owl

Analysis of whether 00:00–04:00 IST grocery orders are economically sustainable, and an evaluation of the randomized free-delivery experiment.

## What is here

- [`report/answer_table.md`](report/answer_table.md): answers to all 12 business questions with SQL.
- [`report/final_report.md`](report/final_report.md): data quality, unit economics, experiment readout, AI judgment, and conclusion.
- [`report/final_report.pdf`](report/final_report.pdf): shareable PDF of the full report with the CFO memo included.
- [`report/cfo_memo.md`](report/cfo_memo.md): one-page decision memo.
- [`report/cleaning_log.csv`](report/cleaning_log.csv): cleaning counts and validation checks.
- [`report/unit_economics.csv`](report/unit_economics.csv): contribution margin by city and hour band.
- [`dashboard/app.py`](dashboard/app.py): interactive Streamlit dashboard.
- `sql/`: DuckDB cleaning and margin logic. `src/`: reproducible analysis scripts.

## Run the dashboard

The dashboard reads the included `dashboard/orders.parquet` file.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r dashboard\requirements.txt
python -m streamlit run dashboard\app.py
```

Open the local URL printed by Streamlit, usually `http://localhost:8501`.

## Rebuild the analysis

The source dataset is intentionally not committed. Download the dataset ZIP from the [project brief](https://d2ufls9ug2ki79.cloudfront.net/uploaded/1797833337810-zippto_night_owl_v1.1.zip), extract its CSV files into `data/raw/`, then run:

```powershell
pip install -r requirements.txt
python src\load.py
python src\clean.py
python src\questions.py
python src\margin.py
python src\export.py
python src\experiment.py
```

The analysis uses DuckDB and pandas. The experiment script prints user-level effects with Welch confidence intervals and p-values, and clustered order-level comparisons. The report documents the estimands and interpretation.

## Definitions

- Night means an order placed from 00:00 through 03:59 IST.
- The launch period starts at 2026-09-28 00:00 IST.
- Customer assignment is the experiment unit. Orders, refunds, and costs are analyzed after timestamp normalization, city mapping, and order deduplication.
- Net revenue follows the supplied cost sheet: 22% of (GMV minus discount) plus delivery fee. Contribution margin then subtracts rider, packaging, and night-store costs.

## Keep the dashboard online

Streamlit Community Cloud sleeps apps after 12 hours without traffic. A health check does not change that host limit. To keep this app running when nobody is viewing it, use the included [Dockerfile](Dockerfile) and [Render Blueprint](render.yaml). The Blueprint selects Render's `starter` paid plan in Singapore and checks Streamlit's built-in `/_stcore/health` endpoint. Render's smallest paid web service is currently listed at $7/month; paid services do not spin down for inactivity.

In the Render dashboard, choose **New → Blueprint**, connect this GitHub repository, and create the service from `render.yaml`. Review the paid plan before confirming. Render will build the Docker image and provide a public `onrender.com` URL.

The existing Streamlit Community Cloud deployment can remain available as a free demo, but it may sleep after inactivity.
