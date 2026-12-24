"""
check_setup.py: checks that Phase 0 is done before we start Phase 1.

Run from the project root with the venv active:
    python scripts/check_setup.py

It checks three things and prints OK / MISSING for each:
  1. the Python packages from requirements.txt can be imported
  2. the Olist CSVs are in data/
  3. Python can log in to MySQL with the details in .env
"""

import importlib
from pathlib import Path

# The project root is the folder above scripts/. Building paths from it
# means the script works no matter which folder you run it from.
ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"

# ---------------------------------------------------------------------------
# 1. Packages
# ---------------------------------------------------------------------------
# Import names aren't always the same as pip names
# (pip install scikit-learn, but you write `import sklearn`).
PACKAGES = ["pandas", "numpy", "matplotlib", "seaborn", "sklearn",
            "sqlalchemy", "pymysql", "dotenv", "jupyterlab", "ipykernel"]

print("1) Python packages")
all_packages_ok = True
for name in PACKAGES:
    try:
        module = importlib.import_module(name)
        version = getattr(module, "__version__", "")
        print(f"   OK       {name} {version}")
    except ImportError:
        all_packages_ok = False
        print(f"   MISSING  {name}  -> run: pip install -r requirements.txt")

# ---------------------------------------------------------------------------
# 2. Data files
# ---------------------------------------------------------------------------
REQUIRED_FILES = [
    "olist_orders_dataset.csv",
    "olist_customers_dataset.csv",
    "olist_order_items_dataset.csv",
    "olist_order_payments_dataset.csv",
    "olist_order_reviews_dataset.csv",
    "olist_products_dataset.csv",
    "product_category_name_translation.csv",
]

print("\n2) Data files in data/")
for filename in REQUIRED_FILES:
    path = DATA_DIR / filename
    if path.exists():
        size_mb = path.stat().st_size / 1_000_000
        print(f"   OK       {filename} ({size_mb:.1f} MB)")
    else:
        print(f"   MISSING  {filename}  -> see data/README.md")

# ---------------------------------------------------------------------------
# 3. MySQL connection
# ---------------------------------------------------------------------------
print("\n3) MySQL connection")
if not all_packages_ok:
    print("   SKIPPED  install the packages first")
elif not (ROOT / ".env").exists():
    print("   MISSING  .env  -> run: cp .env.example .env  and fill it in")
else:
    import os
    from dotenv import load_dotenv
    from sqlalchemy import create_engine, text

    load_dotenv(ROOT / ".env")  # copies the values in .env into os.environ

    # A connection URL looks like:  mysql+pymysql://user:password@host:port/db
    # "mysql+pymysql" means: talk MySQL, using the pymysql driver.
    url = (f"mysql+pymysql://{os.getenv('DB_USER')}:{os.getenv('DB_PASSWORD')}"
           f"@{os.getenv('DB_HOST')}:{os.getenv('DB_PORT')}/{os.getenv('DB_NAME')}")
    try:
        engine = create_engine(url)
        with engine.connect() as conn:
            version = conn.execute(text("SELECT VERSION()")).scalar()
        print(f"   OK       connected to '{os.getenv('DB_NAME')}' as "
              f"'{os.getenv('DB_USER')}' (MySQL {version})")
    except Exception as error:
        # The usual causes: wrong password in .env, the user or database
        # wasn't created, or the MySQL server isn't running.
        print(f"   FAILED   {error.__class__.__name__}: {error}")
