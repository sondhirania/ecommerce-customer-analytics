# export_powerbi.py
# Saves 4 clean CSVs in outputs/ for the Power BI dashboard.
# Run from the project folder: python scripts/export_powerbi.py

import pandas as pd
from sqlalchemy import text

from db import get_engine

engine = get_engine()

# ---------------------------------------------------------------
# 1. orders.csv: one row per order (the main "fact" table)
# ---------------------------------------------------------------
orders = pd.read_sql(text(open("sql/11_powerbi_orders.sql").read()), engine,
                     parse_dates=["purchase_date"])
orders.to_csv("outputs/orders.csv", index=False)
print(f"orders.csv           {len(orders):>7,} rows")

# ---------------------------------------------------------------
# 2. order_items.csv: one row per item, for revenue by category
# ---------------------------------------------------------------
items = pd.read_sql("""
    SELECT i.order_id, i.order_item_id,
           COALESCE(t.product_category_name_english, p.product_category_name, 'unknown') AS category,
           i.price, i.freight_value
    FROM order_items i
    JOIN clean_orders c ON c.order_id = i.order_id
    JOIN products p     ON p.product_id = i.product_id
    LEFT JOIN category_translation t ON t.product_category_name = p.product_category_name
""", engine)
items.to_csv("outputs/order_items.csv", index=False)
print(f"order_items.csv      {len(items):>7,} rows")

# ---------------------------------------------------------------
# 3. customers.csv: one row per real customer, with RFM segment
#    (same rules as notebooks/03_rfm_segmentation.ipynb)
# ---------------------------------------------------------------
orders = orders.sort_values("purchase_date")
snapshot = orders["purchase_date"].max() + pd.Timedelta(days=1)

customers = orders.groupby("customer_unique_id").agg(
    state=("state", "first"),                 # state of their first order
    first_order_date=("purchase_date", "min"),
    last_order_date=("purchase_date", "max"),
    orders=("order_id", "count"),
    shopping_days=("purchase_date", "nunique"),
    total_spent=("order_value", "sum"),
)
customers["cohort_month"] = customers["first_order_date"].dt.to_period("M").dt.to_timestamp()
customers["is_repeat"] = (customers["shopping_days"] >= 2).astype(int)
customers["recency_days"] = (snapshot - customers["last_order_date"]).dt.days
customers["r_score"] = pd.qcut(customers["recency_days"], 5, labels=[5, 4, 3, 2, 1]).astype(int)
customers["m_score"] = pd.qcut(customers["total_spent"], 5, labels=[1, 2, 3, 4, 5]).astype(int)

def segment(row):
    if row["shopping_days"] >= 2:
        if row["r_score"] >= 4:
            return "Champions"
        if row["r_score"] == 3:
            return "Loyal"
        return "At Risk"
    if row["r_score"] >= 4:
        return "New Customers"
    if row["r_score"] >= 2:
        return "One-time Buyers"
    return "Lost"

customers["segment"] = customers.apply(segment, axis=1)
# Fixed display order for charts (Power BI: Sort by column)
order = ["Champions", "Loyal", "At Risk", "New Customers", "One-time Buyers", "Lost"]
customers["segment_order"] = customers["segment"].map({name: i + 1 for i, name in enumerate(order)})
# Marketing's priority list: recent first-time buyers who spent in the top 40%
customers["priority_target"] = ((customers["segment"] == "New Customers") & (customers["m_score"] >= 4)).astype(int)
customers.reset_index().to_csv("outputs/customers.csv", index=False)
print(f"customers.csv        {len(customers):>7,} rows")

# ---------------------------------------------------------------
# 4. cohort_retention.csv: one row per cohort month x months since first order
#    Includes 0s (so averages are right) and skips months after the data ends.
# ---------------------------------------------------------------
orders["cohort_month"] = orders["customer_unique_id"].map(customers["cohort_month"])
orders["month_number"] = ((orders["purchase_date"].dt.year - orders["cohort_month"].dt.year) * 12
                          + orders["purchase_date"].dt.month - orders["cohort_month"].dt.month)
active = orders.groupby(["cohort_month", "month_number"])["customer_unique_id"].nunique()
sizes = customers.groupby("cohort_month").size()
last_month = orders["purchase_date"].max().to_period("M").to_timestamp()

rows = []
for cohort, size in sizes.items():
    if cohort < pd.Timestamp("2017-01-01"):        # 2016 cohorts are too small
        continue
    months_available = (last_month.year - cohort.year) * 12 + last_month.month - cohort.month
    for m in range(1, months_available + 1):       # month 0 is the first order itself
        returned = active.get((cohort, m), 0)
        rows.append({"cohort_month": cohort.date(), "month_number": m, "cohort_size": size,
                     "active_customers": returned, "retention_pct": round(100 * returned / size, 2)})

cohort = pd.DataFrame(rows)
cohort.to_csv("outputs/cohort_retention.csv", index=False)
print(f"cohort_retention.csv {len(cohort):>7,} rows")
