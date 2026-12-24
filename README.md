# E-commerce Customer Retention & Churn Analysis (Olist)

> Work in progress. The full write-up (findings, recommendations, dashboard) comes in Phase 6.

**Business question:** Olist's customers rarely come back. Which customers do return,
what drives repeat purchases, and which customers should marketing target to improve retention?

**Stack:** MySQL · Python (pandas, matplotlib/seaborn, scikit-learn) · Jupyter · Power BI

## Project structure

```
data/        raw Olist CSVs (not committed; see data/README.md)
sql/         schema, loading and analysis queries
notebooks/   Python analysis: RFM segmentation, repeat-purchase model
scripts/     helper scripts (setup check, loaders)
outputs/     clean CSVs exported for Power BI
dashboard/   Power BI file and screenshots
```

## Setup (macOS)

1. **Clone the repo and create a virtual environment**
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   pip install -r requirements.txt
   ```
2. **Download the data** into `data/` (see [data/README.md](data/README.md)).
3. **Credentials:** `cp .env.example .env` and set `DB_PASSWORD` to a password of your choice
   for the project's database user.
4. **MySQL:** install MySQL 8+ and start the server, then run `zsh scripts/setup_mysql.sh`
   (asks for your MySQL root password; creates the `olist` database and the project user).
5. **Check everything:** `python scripts/check_setup.py`
