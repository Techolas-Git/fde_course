"""ETL exercise · STARTER. Kayal Mart: 3 branches send daily sales in 3 formats. Build one pipeline that
cleans them, loads one PostgreSQL table, refreshes a daily summary, is safe to re-run and alerts on failure.

  B1 MG Road   CSV   data/raw/sales/B1_mgroad_YYYY-MM-DD.csv      (done for you below: copy its shape)
  B5 Thrissur  Excel data/raw/sales/B5_thrissur_YYYY-MM-DD.xlsx   TODO
  B4 Kozhikode JSON  data/raw/sales/B4_kozhikode_YYYY-MM-DD.json  TODO

Open each raw file and PROFILE it before you write code (F3.11 checklist). Write your issues list in README.md.
If you use Antigravity or Gemini Code Assist: you decide every rule; check each one against the real file.
Run:  python -m etl_exercise.kayal_etl [--full]
"""
import json
import re
import sys
from datetime import datetime
from pathlib import Path

import pandas as pd
import psycopg

from pipeline.common import ROOT, setting, get_logger, send_telegram

SALES_DIR = ROOT / "data" / "raw" / "sales"
PRODUCTS = pd.read_csv(ROOT / "data" / "raw" / "kayal_products.csv")
NAME_TO_ID = {re.sub(r"\s+", " ", n.lower()): pid for pid, n in zip(PRODUCTS["product_id"], PRODUCTS["product"])}
PRICE = dict(zip(PRODUCTS["product_id"], PRODUCTS["unit_price"]))
COLS = ["branch_id", "bill_no", "line_no", "sale_date", "product_id", "qty", "amount"]

SCHEMA = """
CREATE TABLE IF NOT EXISTS sales_lines (
    branch_id  text NOT NULL,
    bill_no    text NOT NULL,
    line_no    int  NOT NULL,
    sale_date  date NOT NULL,
    product_id text NOT NULL,
    qty        int  NOT NULL CHECK (qty > 0),
    amount     numeric(10,2) NOT NULL CHECK (amount >= 0),
    source_file text NOT NULL,
    PRIMARY KEY (branch_id, bill_no, line_no)
);
CREATE TABLE IF NOT EXISTS daily_summary (
    sale_date date NOT NULL,
    branch_id text NOT NULL,
    bills     int NOT NULL,
    lines     int NOT NULL,
    revenue   numeric(12,2) NOT NULL,
    PRIMARY KEY (sale_date, branch_id)
);
CREATE TABLE IF NOT EXISTS load_log (
    source_file text PRIMARY KEY,
    rows_loaded int NOT NULL,
    loaded_at   timestamptz NOT NULL DEFAULT now()
)"""


def product_id(name):
    """'MATTA RICE 5 KG' or 'Matta rice 5 kg' -> 'P01'. Unknown names raise KeyError (we want to know)."""
    key = re.sub(r"\s+", " ", str(name).strip().lower())
    return NAME_TO_ID[key]


# ── EXTRACT ─────────────────────────────────────────────────────────────────────
def extract_b1(path):
    """Done for you. Every extract function must return exactly these 7 columns (COLS)."""
    df = pd.read_csv(path)
    return pd.DataFrame({"branch_id": "B1", "bill_no": df["bill_no"], "line_no": df["line_no"],
                         "sale_date": pd.to_datetime(df["date"], format="%Y-%m-%d").dt.date,
                         "product_id": df["product"].map(product_id), "qty": df["qty"], "amount": df["amount"].astype(float)})


def rupees(text):
    """TODO: '₹1,250.00' -> 1250.0"""
    raise NotImplementedError


def extract_b5(path):
    """TODO: Thrissur Excel. Profile it first: which row is the header? What's in the last row?
    What date format? What do the amounts look like? Is any line in there twice?"""
    raise NotImplementedError


def extract_b4(path):
    """TODO: Kozhikode JSON from the POS API. One file = one business day with a list of bills,
    each with a list of items (sku, name, qty, unit_price). Make one row per item; line_no counts from 1."""
    raise NotImplementedError


EXTRACTORS = {"B1": extract_b1, "B5": extract_b5, "B4": extract_b4}


# ── TRANSFORM ───────────────────────────────────────────────────────────────────
def transform(df):
    """TODO: checks every branch's rows must pass. Raise ValueError with a clear message if:
    a (bill_no, line_no) appears twice · qty <= 0 · amount differs from qty × price list by more than ₹0.50"""
    return df[COLS].copy()


# ── LOAD ────────────────────────────────────────────────────────────────────────
def load(cur, df, source_file):
    """TODO: upsert every row into sales_lines (INSERT … ON CONFLICT (branch_id, bill_no, line_no) DO UPDATE …),
    then record the file in load_log (also an upsert)."""
    raise NotImplementedError


def refresh_summary(cur, dates):
    """TODO: for each date touched: DELETE that date from daily_summary, then INSERT … SELECT from sales_lines
    (bills = count of distinct bill_no, lines = count(*), revenue = sum(amount)) grouped by date and branch."""
    raise NotImplementedError


def run(full=False, files=None):
    """TODO (the shape is given; fill in the marked parts):
    - connect, create the tables, read which files are already in load_log
    - for each file: skip it if already loaded (unless --full); otherwise extract → transform → load
      inside try/except, commit per file, rollback + remember the error if it fails
    - refresh the summary for the dates you loaded
    - log one line per file and a final count; if any file failed, send_telegram(...) and return 1"""
    log = get_logger("kayal_etl")
    files = files or sorted(p for p in SALES_DIR.iterdir() if p.suffix in (".csv", ".xlsx", ".json"))
    log.info("found %d files", len(files))
    raise NotImplementedError


if __name__ == "__main__":
    sys.exit(run(full="--full" in sys.argv))
