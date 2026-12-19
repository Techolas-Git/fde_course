"""Save searches to PostgreSQL and read the last few back."""
import os
import psycopg
from dotenv import load_dotenv

load_dotenv()


def get_conn():
    return psycopg.connect(host=os.getenv("PGHOST"), port=os.getenv("PGPORT", "5432"), dbname=os.getenv("PGDATABASE"),
                           user=os.getenv("PGUSER"), password=os.getenv("PGPASSWORD"))


def save_search(conn, city, region, temp_now):
    # TODO: INSERT with %s placeholders, then commit
    pass


def last_searches(conn, n=5):
    # TODO: newest first, at most n rows
    pass
