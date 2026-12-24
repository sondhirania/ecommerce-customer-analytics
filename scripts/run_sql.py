# run_sql.py
# Runs every query in a .sql file and prints each result as a table.
# Run: python scripts/run_sql.py sql/02_data_quality.sql

import sys

import pandas as pd
from sqlalchemy import text

from db import get_engine

sql_file = sys.argv[1]
queries = open(sql_file).read().split(";")

with get_engine().begin() as conn:
    for query in queries:
        if not query.strip():
            continue
        # Use the last comment above the query as its title
        title = [line for line in query.strip().splitlines() if line.startswith("--")][-1]
        print("\n" + title)
        result = conn.execute(text(query))
        if result.returns_rows:  # SELECTs return rows; CREATE VIEW doesn't
            print(pd.DataFrame(result.fetchall(), columns=result.keys()).to_string(index=False))
