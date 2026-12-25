# E-commerce Customer Retention & Churn Analysis (Olist)

> Work in progress. The full write-up (findings, recommendations, dashboard) comes in Phase 6.

**Business question:** Olist's customers rarely come back. Which customers do return,
what drives repeat purchases, and which customers should marketing target to improve retention?

**Stack:** MySQL · Python (pandas, matplotlib/seaborn, scikit-learn) · Jupyter · Power BI

## Folders

- `data/`: raw CSVs from Kaggle (not on GitHub)
- `sql/`: database setup and analysis queries
- `notebooks/`: Python analysis and model
- `scripts/`: setup helpers
- `outputs/`: clean CSVs for Power BI
- `dashboard/`: Power BI file

## Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env              # then set DB_PASSWORD in .env
zsh scripts/setup_mysql.sh        # asks for your MySQL root password
python scripts/check_setup.py     # should print OK for everything
python scripts/load_data.py       # create tables and load the CSVs
python scripts/run_sql.py sql/02_data_quality.sql   # data quality checks
python scripts/run_sql.py sql/03_clean_orders.sql   # build the clean_orders view
python scripts/run_sql.py sql/04_monthly_trend.sql  # any analysis file 04-09
python scripts/export_powerbi.py  # CSVs for Power BI -> outputs/ (see dashboard/dashboard_spec.md)
```

Download the data first: see [data/README.md](data/README.md).
