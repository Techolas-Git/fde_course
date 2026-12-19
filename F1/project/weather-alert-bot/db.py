import os
import psycopg
from dotenv import load_dotenv

load_dotenv()


def get_conn():
    return psycopg.connect(host=os.getenv("PGHOST"), port=os.getenv("PGPORT", "5432"), dbname=os.getenv("PGDATABASE"),
                           user=os.getenv("PGUSER"), password=os.getenv("PGPASSWORD"))
