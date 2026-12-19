"""Interview Prep Set 9 · Practical coding: 5 'clean this data' tasks (about 45 min in total).
Fill in each function. The tests at the bottom tell you when you are done:
    python -m pytest -q ip_set9_starter.py
Rules: no AI tools for this set (it is interview practice). Time yourself: the minutes are next to each task."""
import re
from collections import OrderedDict

import pandas as pd


# 1 · Normalise Indian mobile numbers (8 min)
def normalise_mobile(raw):
    """Return '+91XXXXXXXXXX' for a valid Indian mobile (10 digits starting 6-9), else None."""
    raise NotImplementedError


# 2 · Parse money text to rupees (8 min)
def parse_amount(raw):
    """'₹1,250.50' -> 1250.5, 'Rs. 300' -> 300.0, '1.2k' -> 1200.0, '2.5 lakh' -> 250000.0, '' -> None."""
    raise NotImplementedError


# 3 · De-duplicate customers by email, keep the latest (10 min)
def dedupe_latest(records):
    """records: list of dicts with 'email' and 'updated' (YYYY-MM-DD). Emails compare case- and space-insensitive.
    Keep the record with the latest 'updated' per email, in order of first appearance."""
    raise NotImplementedError


# 4 · Split 'City - PIN' text (8 min)
def split_city_pin(raw):
    """'Kochi - 682001', 'Thrissur,680001', 'kozhikode 673001' -> ('Kochi', '682001'). Bad PIN -> (city, None)."""
    raise NotImplementedError


# 5 · Fill missing values with the group median and report (12 min)
def fill_group_median(df, value_col, group_col):
    """Fill NaN in value_col with the median of its group; return (new_df, {group: number filled}).
    Add a <value_col>_filled flag column so nobody mistakes a filled value for a real one."""
    raise NotImplementedError


# ── tests (don't change) ─────────────────────────────────────────────────────
def test_mobile():
    assert normalise_mobile("+91 98470 12345") == "+919847012345"
    assert normalise_mobile("098470-12345") == "+919847012345"
    assert normalise_mobile("12345") is None and normalise_mobile("5847012345") is None

def test_amount():
    assert parse_amount("₹1,250.50") == 1250.5 and parse_amount("Rs. 300") == 300.0
    assert parse_amount("1.2k") == 1200.0 and parse_amount("2.5 lakh") == 250000.0 and parse_amount(" ") is None

def test_dedupe():
    rows = [{"email": "A@x.com", "updated": "2025-01-01"}, {"email": "b@x.com", "updated": "2025-02-01"},
            {"email": " a@x.com", "updated": "2025-03-01"}]
    out = dedupe_latest(rows)
    assert [r["updated"] for r in out] == ["2025-03-01", "2025-02-01"]

def test_city_pin():
    assert split_city_pin("Kochi - 682001") == ("Kochi", "682001")
    assert split_city_pin("kozhikode 673001") == ("Kozhikode", "673001")
    assert split_city_pin("Thrissur,68000") == ("Thrissur", None)

def test_fill_group_median():
    df = pd.DataFrame({"city": ["Kochi", "Kochi", "Kochi", "Thrissur", "Thrissur"], "rent": [20000, None, 30000, 12000, None]})
    out, report = fill_group_median(df, "rent", "city")
    assert out["rent"].tolist() == [20000, 25000, 30000, 12000, 12000] and report == {"Kochi": 1, "Thrissur": 1}

