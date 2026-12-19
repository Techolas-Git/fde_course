"""House price demo · ETL pipeline: raw Excel export → cleaning rules → PostgreSQL table `houses`.

Safe to re-run: every row is an upsert on listing_id (INSERT … ON CONFLICT DO UPDATE),
so running it twice never duplicates a house.
Run:   python -m pipeline.house_pipeline            (from the F3 folder)
Cron:  see README.md → "Schedule it".
"""
import os
import sys
from pathlib import Path

import pandas as pd
import psycopg

from cleaning.house_clean import read_raw, clean_all, validate, log_markdown
from pipeline.common import ROOT, setting, get_logger, send_telegram

RAW = Path(os.environ.get("HOUSE_RAW", ROOT / "data" / "raw" / "kochi_housing_raw.xlsx"))
CLEAN = ROOT / "data" / "clean"

CREATE = """
CREATE TABLE IF NOT EXISTS houses (
    listing_id     text PRIMARY KEY,
    locality       text NOT NULL,
    city           text NOT NULL,
    bhk            int,
    area_sqft      numeric(8,1),
    price_rupees   bigint NOT NULL CHECK (price_rupees > 0),
    listed_on      date NOT NULL,
    age_yrs        int,
    furnishing     text,
    parking        text,
    price_outlier  boolean NOT NULL DEFAULT false,
    loaded_at      timestamptz NOT NULL DEFAULT now()
)"""

UPSERT = """
INSERT INTO houses (listing_id, locality, city, bhk, area_sqft, price_rupees, listed_on, age_yrs, furnishing, parking, price_outlier)
VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
ON CONFLICT (listing_id) DO UPDATE SET
    locality = EXCLUDED.locality, city = EXCLUDED.city, bhk = EXCLUDED.bhk, area_sqft = EXCLUDED.area_sqft,
    price_rupees = EXCLUDED.price_rupees, listed_on = EXCLUDED.listed_on, age_yrs = EXCLUDED.age_yrs,
    furnishing = EXCLUDED.furnishing, parking = EXCLUDED.parking, price_outlier = EXCLUDED.price_outlier,
    loaded_at = now()
RETURNING (xmax = 0) AS inserted"""


def none_if_nan(v):
    return None if pd.isna(v) else v


def extract(log):
    log.info("EXTRACT %s", RAW.name)
    raw = read_raw(RAW)
    log.info("  %d raw rows from %d sheets", len(raw), raw["source_sheet"].nunique())
    return raw


def transform(raw, log):
    log.info("TRANSFORM: %s", "cleaning rules from cleaning/house_clean.py")
    df, steps = clean_all(raw)
    failed = [name for name, ok in validate(df) if not ok]
    if failed:
        raise ValueError(f"validation failed: {failed}")
    CLEAN.mkdir(exist_ok=True)
    df.to_csv(CLEAN / "houses_clean.csv", index=False)
    (CLEAN / "cleaning_log_houses.md").write_text("# Cleaning log: Kochi housing\n\n" + log_markdown(steps) + "\n", encoding="utf-8")
    log.info("  %d clean rows, all %d checks passed", len(df), len(validate(df)))
    return df


def load(df, log):
    log.info("LOAD into PostgreSQL table houses")
    inserted = updated = 0
    with psycopg.connect(setting("DATABASE_URL")) as conn:
        cur = conn.cursor()
        cur.execute(CREATE)
        for r in df.itertuples(index=False):
            cur.execute(UPSERT, (r.listing_id, r.locality, r.city, none_if_nan(r.bhk), none_if_nan(r.area_sqft),
                                 int(r.price_rupees), r.listed_on.date(), none_if_nan(r.age_yrs), r.furnishing,
                                 r.parking, bool(r.price_outlier)))
            if cur.fetchone()[0]:
                inserted += 1
            else:
                updated += 1
        cur.execute("SELECT count(*) FROM houses")
        total = cur.fetchone()[0]
    log.info("  inserted %d, updated %d, table now has %d rows", inserted, updated, total)
    return inserted, updated, total


def main():
    log = get_logger("house_pipeline")
    try:
        df = transform(extract(log), log)
        load(df, log)
        log.info("DONE")
        return 0
    except Exception as e:
        log.exception("FAILED: %s", e)
        send_telegram(f"ALERT house_pipeline failed: {e}\nLog: {log.log_path.name}", log)
        return 1


if __name__ == "__main__":
    sys.exit(main())
