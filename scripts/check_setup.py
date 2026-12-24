# check_setup.py
# Quick test that the project is ready: are the CSVs in data/,
# and can Python log in to MySQL?
# Run: python scripts/check_setup.py

from pathlib import Path

from sqlalchemy import text

from db import get_engine

data_folder = Path(__file__).parent.parent / "data"

csv_files = [
    "olist_orders_dataset.csv",
    "olist_customers_dataset.csv",
    "olist_order_items_dataset.csv",
    "olist_order_payments_dataset.csv",
    "olist_order_reviews_dataset.csv",
    "olist_products_dataset.csv",
    "product_category_name_translation.csv",
]

# 1. Check every CSV is there
for name in csv_files:
    status = "OK     " if (data_folder / name).exists() else "MISSING"
    print(status, name)

# 2. Log in to MySQL with the details saved in .env
with get_engine().connect() as conn:
    version = conn.execute(text("SELECT VERSION()")).scalar()
    print("OK      MySQL connection, version", version)
