# load_data.py
# Creates the tables (sql/01_create_tables.sql), then loads each CSV into its table.
# Run from the project folder: python scripts/load_data.py

import pandas as pd
from sqlalchemy import text

from db import get_engine

engine = get_engine()

# 1. Create the tables. The .sql file holds several statements separated by ";"
with engine.begin() as conn:
    sql = open("sql/01_create_tables.sql").read()
    for statement in sql.split(";"):
        if statement.strip():
            conn.execute(text(statement))
print("Tables created")

# 2. Load the CSVs. Parent tables come first, because a foreign key
#    can only point at rows that already exist.
csv_to_table = {
    "product_category_name_translation.csv": "category_translation",
    "olist_products_dataset.csv": "products",
    "olist_customers_dataset.csv": "customers",
    "olist_orders_dataset.csv": "orders",
    "olist_order_items_dataset.csv": "order_items",
    "olist_order_payments_dataset.csv": "order_payments",
    "olist_order_reviews_dataset.csv": "order_reviews",
}

for csv_name, table in csv_to_table.items():
    df = pd.read_csv("data/" + csv_name)
    # if_exists="append": put rows into the table we created (keeps our keys and types)
    df.to_sql(table, engine, if_exists="append", index=False, chunksize=5000)
    print(f"Loaded {len(df):>7,} rows into {table}")
