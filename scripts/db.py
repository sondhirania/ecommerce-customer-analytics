# db.py
# One place for the MySQL connection, so other scripts just do:
#     from db import get_engine

import os

from dotenv import load_dotenv
from sqlalchemy import create_engine


def get_engine():
    load_dotenv()  # reads DB_USER, DB_PASSWORD, ... from .env
    url = (f"mysql+pymysql://{os.getenv('DB_USER')}:{os.getenv('DB_PASSWORD')}"
           f"@{os.getenv('DB_HOST')}:{os.getenv('DB_PORT')}/{os.getenv('DB_NAME')}")
    return create_engine(url)
