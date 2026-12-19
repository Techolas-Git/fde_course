"""DON'T copy this one. A load that is NOT safe to re-run (plain INSERT, no key).
Run it twice and count the rows, to see why F3.13 uses ON CONFLICT."""
import sys

import pandas as pd
import psycopg

from pipeline.common import ROOT, setting

df = pd.read_csv(ROOT / "data" / "clean" / "houses_clean.csv")
with psycopg.connect(setting("DATABASE_URL")) as conn:
    cur = conn.cursor()
    cur.execute("CREATE TABLE IF NOT EXISTS houses_naive (listing_id text, locality text, price_rupees bigint)")
    for r in df.itertuples(index=False):
        cur.execute("INSERT INTO houses_naive VALUES (%s, %s, %s)", (r.listing_id, r.locality, int(r.price_rupees)))
    cur.execute("SELECT count(*), count(DISTINCT listing_id) FROM houses_naive")
    rows, distinct = cur.fetchone()
print(f"houses_naive: {rows} rows, {distinct} distinct listings")
sys.exit(0)
