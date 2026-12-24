# check_setup.py
# Quick test that the project is ready: are the CSVs in data/,
# and can Python log in to MySQL?
# Run: python scripts/check_setup.py

import os
from pathlib import Path

from dotenv import load_dotenv
from sqlalchemy import create_engine, text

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
load_dotenv()
url = (f"mysql+pymysql://{os.getenv('DB_USER')}:{os.getenv('DB_PASSWORD')}"
       f"@{os.getenv('DB_HOST')}:{os.getenv('DB_PORT')}/{os.getenv('DB_NAME')}")

with create_engine(url).connect() as conn:
    version = conn.execute(text("SELECT VERSION()")).scalar()
    print("OK      MySQL connection, version", version)
