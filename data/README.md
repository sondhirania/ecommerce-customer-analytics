# Data folder

The raw CSVs are **not** committed to GitHub (see `.gitignore`). Anyone cloning
this repo downloads them from Kaggle themselves.

## Source

**Brazilian E-Commerce Public Dataset by Olist** on Kaggle:
https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce

Click **Download** (you need a free Kaggle account), unzip, and put the CSVs
directly in this `data/` folder. Don't put them in a subfolder.

## Files

| File | Used? | What one row is |
|---|---|---|
| `olist_orders_dataset.csv` | Yes | one order: status and purchase/delivery timestamps |
| `olist_customers_dataset.csv` | Yes | one customer *per order* (`customer_id`) plus the real person (`customer_unique_id`), city, state |
| `olist_order_items_dataset.csv` | Yes | one item line inside an order: product, seller, price, freight |
| `olist_order_payments_dataset.csv` | Yes | one payment for an order: type, installments, value |
| `olist_order_reviews_dataset.csv` | Yes | one review score (1-5) for an order |
| `olist_products_dataset.csv` | Yes | one product and its category (in Portuguese) |
| `product_category_name_translation.csv` | Yes | Portuguese category name → English |
| `olist_sellers_dataset.csv` | Optional | one seller and their location |
| `olist_geolocation_dataset.csv` | No | ~1M zip-code lat/long rows. Not needed for this project |

You can keep all 9 files. The project will only load the 7 marked "Yes".

## Check

From the project root, with the venv active:

```bash
python scripts/check_setup.py
```

It tells you which files are missing.
