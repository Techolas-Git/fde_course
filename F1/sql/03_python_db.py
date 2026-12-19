"""F1.16: talk to PostgreSQL from Python with psycopg.
Run:  python3 sql/03_python_db.py   (after 01_subscribers.sql, with your .env filled in)"""
import os, psycopg
from dotenv import load_dotenv

load_dotenv()      # reads .env into os.environ
conn = psycopg.connect(host=os.getenv("PGHOST"),
    dbname=os.getenv("PGDATABASE"), user=os.getenv("PGUSER"),
    password=os.getenv("PGPASSWORD"))

with conn.cursor() as cur:
    cur.execute("SELECT name, max_temp FROM subscribers"
                " ORDER BY name")
    for name, max_temp in cur.fetchall():
        print(f"{name:<15} alerts above {max_temp} °C")
    cur.execute("INSERT INTO subscribers (name, chat_id,"
                " city_id) VALUES (%s, %s, %s)",
                ("Lakshmi Iyer", 999000111, 1))
    print("Inserted rows:", cur.rowcount)
conn.commit()   # without this the new row disappears
conn.close()
