"""F1.16: what happens when you forget conn.commit().
Run:  python3 sql/05_forgot_commit.py"""
import os
import psycopg
from dotenv import load_dotenv

load_dotenv()
settings = dict(host=os.getenv("PGHOST"), dbname=os.getenv("PGDATABASE"),
                user=os.getenv("PGUSER"), password=os.getenv("PGPASSWORD"))

conn = psycopg.connect(**settings)
conn.execute("INSERT INTO cities (name, district) VALUES (%s, %s)", ("Munnar", "Idukki"))
print("Inside this connection:", conn.execute("SELECT COUNT(*) FROM cities").fetchone()[0], "cities")
conn.close()            # closed WITHOUT commit

conn = psycopg.connect(**settings)
print("After reconnecting:   ", conn.execute("SELECT COUNT(*) FROM cities").fetchone()[0], "cities")
conn.close()

# Tip: "with psycopg.connect(...) as conn:" commits for you when the block ends without an error.
with psycopg.connect(**settings) as conn:
    conn.execute("INSERT INTO cities (name, district) VALUES (%s, %s)", ("Munnar", "Idukki"))
with psycopg.connect(**settings) as conn:
    print("After a with-block:   ", conn.execute("SELECT COUNT(*) FROM cities").fetchone()[0], "cities")
