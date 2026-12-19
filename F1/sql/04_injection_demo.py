"""F1.16: why we NEVER build SQL with f-strings.
Run:  python3 sql/04_injection_demo.py"""
import os
import psycopg
from dotenv import load_dotenv

load_dotenv()
conn = psycopg.connect(host=os.getenv("PGHOST"), dbname=os.getenv("PGDATABASE"),
                       user=os.getenv("PGUSER"), password=os.getenv("PGPASSWORD"))
cur = conn.cursor()

name = "x' OR '1'='1"   # what a sneaky user types into "Find subscriber by name"

# BAD: the user's text becomes part of the SQL command itself
bad_sql = f"SELECT name, chat_id FROM subscribers WHERE name = '{name}'"
print("BAD query sent:", bad_sql)
cur.execute(bad_sql)
print("BAD result:", len(cur.fetchall()), "rows leaked")

# GOOD: the SQL and the value travel separately; the value is only ever data
cur.execute("SELECT name, chat_id FROM subscribers WHERE name = %s", (name,))
print("GOOD result:", len(cur.fetchall()), "rows")

conn.close()
