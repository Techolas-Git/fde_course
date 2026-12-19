"""Cleaning rules for the Kochi Homes Realty listings export (house price demo).

Every rule is one small function, so it can be tested, re-run and explained.
raw/ is never edited: read from data/raw, write to data/clean.
The client's answers that these rules depend on are in CLIENT_QUESTIONS.md.
"""
import re
from datetime import datetime, date

import numpy as np
import pandas as pd

MISSING = ["NA", "N/A", "n/a", "na", "-", "--", "", " "]

# ── 1. Read the export ──────────────────────────────────────────────────────────
def read_raw(path):
    """Read both office sheets. Header is on row 3; drop the blank and TOTAL rows."""
    sheets = pd.read_excel(path, sheet_name=None, header=2, dtype=str, na_values=MISSING, keep_default_na=False)
    parts = []
    for name, df in sheets.items():
        df = df.dropna(how="all")
        df = df[df["Listing ID"].str.startswith("KH-", na=False)]  # drops 'TOTAL' row
        df["source_sheet"] = name
        parts.append(df)
    return pd.concat(parts, ignore_index=True)


def snake_case(cols):
    """'Age (yrs)' -> 'age_yrs', 'Listing ID' -> 'listing_id'."""
    return [re.sub(r"_+", "_", re.sub(r"[^a-z0-9]+", "_", c.lower())).strip("_") for c in cols]


# ── 2. Units: prices and areas ─────────────────────────────────────────────────
def price_to_rupees(value, sheet=None):
    """'85 lakh', '85 L', '1.2 Cr', '₹ 92,50,000', 9250000 -> rupees (int).
    Bare numbers under 10,000 are lakh: the Kakkanad office types '85.5' for ₹85.5 lakh
    (client answer Q1). `sheet` is kept so a future office rule can use it."""
    if value is None or (isinstance(value, float) and np.isnan(value)):
        return np.nan
    s = str(value).strip().replace("₹", "").replace("Rs", "").replace(",", "").strip()
    if s == "":
        return np.nan
    m = re.fullmatch(r"([\d.]+)\s*(cr|crore)", s, re.I)
    if m:
        return int(round(float(m.group(1)) * 1_00_00_000))
    m = re.fullmatch(r"([\d.]+)\s*(l|lakh|lakhs|lac)", s, re.I)
    if m:
        return int(round(float(m.group(1)) * 1_00_000))
    num = float(s)  # raises ValueError for text we don't understand: good, we want to know
    if num < 10_000:
        return int(round(num * 1_00_000))  # a bare lakh figure (no flat costs under ₹10,000)
    return int(round(num))  # already rupees


def format_inr(rupees):
    """8500000 -> '85,00,000' (Indian grouping: last 3 digits, then pairs)."""
    s = str(int(rupees)); head, tail = s[:-3], s[-3:]
    while len(head) > 2:
        tail = head[-2:] + "," + tail
        head = head[:-2]
    return f"{head},{tail}" if head else tail


SQM_TO_SQFT = 10.764


def area_to_sqft(value):
    """'1250 sqft' -> 1250.0, '116 sq m' -> 1249.0, 'NA' -> NaN."""
    if value is None or (isinstance(value, float) and np.isnan(value)):
        return np.nan
    s = str(value).strip().lower().replace(",", "")
    m = re.fullmatch(r"([\d.]+)\s*(sq\.?\s*m|sqm|m2)", s)
    if m:
        return round(float(m.group(1)) * SQM_TO_SQFT)
    m = re.fullmatch(r"([\d.]+)\s*(sq\.?\s*ft|sqft|ft2)?", s)
    if m:
        return float(m.group(1))
    return np.nan


# ── 3. Text: spellings ─────────────────────────────────────────────────────────
LOCALITY_MAP = {
    "kakkanad": "Kakkanad", "kakanad": "Kakkanad",
    "edappally": "Edappally", "edapally": "Edappally", "edapalli": "Edappally",
    "vyttila": "Vyttila", "vytilla": "Vyttila",
    "kaloor": "Kaloor", "kalloor": "Kaloor",
    "palarivattom": "Palarivattom", "palarivattam": "Palarivattom",
    "panampilly nagar": "Panampilly Nagar", "panampilly ngr": "Panampilly Nagar", "panampilly": "Panampilly Nagar",
    "thrippunithura": "Thrippunithura", "tripunithura": "Thrippunithura", "thripunithura": "Thrippunithura",
    "aluva": "Aluva", "alwaye": "Aluva",
}


def standardise_locality(value):
    """Trim, lower-case, then map every known spelling to one standard name.
    Unknown spellings raise KeyError so a new variant is never silently kept."""
    key = re.sub(r"\s+", " ", str(value).strip().lower())
    return LOCALITY_MAP[key]


def standardise_city(value):
    """Kochi, Cochin, Ernakulam, EKM are one city for this client (client answer Q4)."""
    key = str(value).strip().lower()
    if key in {"kochi", "cochin", "ernakulam", "ekm"}:
        return "Kochi"
    raise KeyError(value)


# ── 4. Dates (Indian: day first) ───────────────────────────────────────────────
DATE_FORMATS = ["%d/%m/%Y", "%Y-%m-%d", "%d-%b-%Y", "%d.%m.%Y", "%B %d, %Y", "%d-%m-%Y"]


def parse_indian_date(value):
    """Try each known format in turn. 03/04/2025 is 3 April (day first), never 4 March."""
    if value is None or (isinstance(value, float) and np.isnan(value)):
        return pd.NaT
    s = str(value).strip()
    for fmt in DATE_FORMATS:
        try:
            return pd.Timestamp(datetime.strptime(s, fmt))
        except ValueError:
            continue
    return pd.NaT


# ── 5. Phone numbers ───────────────────────────────────────────────────────────
def normalise_phone(value):
    """'+91 98470 12345', '098470-12345', '9847012345' -> '+91 98470 12345'."""
    digits = re.sub(r"\D", "", str(value))
    if len(digits) >= 10 and digits[-10] in "6789":
        d = digits[-10:]
        return f"+91 {d[:5]} {d[5:]}"
    return np.nan


# ── 6. Impossible values → missing, with a flag ────────────────────────────────
RULES = {"area_sqft": (200, 20_000), "bhk": (1, 10), "age_yrs": (0, 80)}


def blank_impossible(df, col, lo, hi):
    """Values outside [lo, hi] can't be real: set to NaN and flag the row (never delete it)."""
    bad = df[col].notna() & ~df[col].between(lo, hi)
    df = df.copy()
    df.loc[bad, col] = np.nan
    df[f"{col}_was_impossible"] = bad
    return df, int(bad.sum())


# ── 7. Duplicates ──────────────────────────────────────────────────────────────
NEAR_KEY = ["locality", "bhk", "area_sqft", "price_rupees", "listed_on"]


def drop_exact_duplicates(df):
    return df.drop_duplicates(ignore_index=True)


def drop_near_duplicates(df):
    """Same flat listed by both offices: same locality, BHK, area, price and date, new ID.
    Keep the first, and keep a note of the ID we dropped."""
    dup = df.duplicated(subset=NEAR_KEY, keep="first") & df["area_sqft"].notna()
    dropped = df.loc[dup, "listing_id"].tolist()
    return df.loc[~dup].reset_index(drop=True), dropped


# ── 8. Outliers: flag, don't delete ────────────────────────────────────────────
def flag_price_outliers(df, k=3.0):
    """Flag prices more than k × IQR above Q3 or below Q1 (the 'far out' fence).
    We flag and ask the client; we never delete an outlier on our own."""
    p = df["price_rupees"]
    q1, q3 = p.quantile([0.25, 0.75])
    lo, hi = q1 - k * (q3 - q1), q3 + k * (q3 - q1)
    out = df.copy()
    out["price_per_sqft"] = (p / df["area_sqft"]).round(0)
    out["price_outlier"] = ~p.between(lo, hi)
    return out


# ── 9. Run every rule and keep a cleaning log ──────────────────────────────────
def clean_all(raw):
    """Return (clean DataFrame, cleaning log list). The log records rows before/after for each rule."""
    log = []

    def note(rule, why, before, after, changed):
        log.append({"rule": rule, "why": why, "rows_before": before, "rows_after": after, "rows_changed": changed})

    df = raw.copy()
    df.columns = snake_case(df.columns)
    n = len(df)
    note("Read both sheets, drop title/blank/TOTAL rows", "Export has a merged title row and a totals row per sheet", n, n, 0)

    df = drop_exact_duplicates(df)
    note("Drop exact duplicate rows", "Same row pasted twice (identical in every column)", n, len(df), n - len(df)); n = len(df)

    raw_price = df["price"].copy()
    df["price_rupees"] = [price_to_rupees(v, s) for v, s in zip(df["price"], df["source_sheet"])]
    note("Price text → rupees", "Mixed 'lakh', 'L', 'Cr', '₹ 92,50,000'; bare numbers < 10,000 are lakh (client Q1)", n, n, int((raw_price.astype(str) != df["price_rupees"].astype(str)).sum()))

    df["area_sqft"] = df["area"].map(area_to_sqft)
    note("Area → sq ft", "Some areas in 'sq m' or with 'sqft' text; NA/-/blank = missing", n, n, int(df["area"].astype(str).str.contains("sq", na=False).sum()))

    before = df["locality"].copy()
    df["locality"] = df["locality"].map(standardise_locality)
    note("Standardise locality spellings", "Same place spelt several ways (Edapally/Edappally…)", n, n, int((before != df["locality"]).sum()))

    before = df["city"].copy()
    df["city"] = df["city"].map(standardise_city)
    note("City → 'Kochi'", "Kochi/Cochin/Ernakulam/EKM mean the same city (client Q4)", n, n, int((before != df["city"]).sum()))

    df["listed_on"] = df["listed_on"].map(parse_indian_date)
    note("Parse listed_on (5 formats, day first)", "dd/mm/yyyy, ISO, 12-Mar-2025, dd.mm.yyyy, 'March 12, 2025'", n, n, n)

    df["agent_phone"] = df["agent_phone"].map(normalise_phone)
    note("Phone → '+91 XXXXX XXXXX'", "Four phone styles", n, n, n)

    for col in ["bhk", "age_yrs"]:
        df[col] = pd.to_numeric(df[col], errors="coerce")
    for col, (lo, hi) in RULES.items():
        df, k = blank_impossible(df, col, lo, hi)
        note(f"Impossible {col} → missing + flag", f"Outside {lo}–{hi} can't be real; kept row, asked client", n, n, k)

    df["furnishing"] = df["furnishing"].fillna("Unknown")
    df["parking"] = df["parking"].fillna("Unknown")
    df["area_missing"] = df["area_sqft"].isna()
    note("Missing furnishing/parking → 'Unknown'; area left missing + flag", "Never invent an area; a label is honest for text", n, n, int(df["area_missing"].sum()))

    df, dropped = drop_near_duplicates(df)
    note("Drop near-duplicates (same flat, both offices)", "Same locality/BHK/area/price/date with a new ID (client Q5)", n, len(df), len(dropped)); n = len(df)

    df = flag_price_outliers(df)
    note("Flag price outliers, 3 × IQR (not removed)", "Client confirmed the ₹6.4 Cr villa is real (Q6)", n, n, int(df["price_outlier"].sum()))

    df["price_lakh"] = (df["price_rupees"] / 1e5).round(2)
    keep = ["listing_id", "locality", "city", "bhk", "area_sqft", "price_rupees", "price_lakh", "price_per_sqft", "listed_on",
            "age_yrs", "furnishing", "parking", "agent_phone", "source_sheet", "area_missing", "area_sqft_was_impossible",
            "bhk_was_impossible", "age_yrs_was_impossible", "price_outlier"]
    return df[keep], log


def validate(df):
    """Checks that must pass after cleaning. Returns a list of (check, passed)."""
    today = pd.Timestamp(date.today())
    return [
        ("listing_id is unique", df["listing_id"].is_unique),
        ("no missing or negative prices", bool(df["price_rupees"].notna().all() and (df["price_rupees"] > 0).all())),
        ("prices between ₹5 lakh and ₹50 Cr", bool(df["price_rupees"].between(5e5, 5e8).all())),
        ("every listed_on parsed, 2024 → today", bool(df["listed_on"].notna().all() and df["listed_on"].between("2024-01-01", today).all())),
        ("bhk 1–10 where known", bool(df["bhk"].dropna().between(1, 10).all())),
        ("one city only", df["city"].nunique() == 1),
        ("8 standard localities", df["locality"].nunique() == 8),
    ]


def log_markdown(log):
    lines = ["| # | Rule | Why | Rows before | Rows after | Rows changed |", "|---|---|---|---|---|---|"]
    for i, r in enumerate(log, 1):
        lines.append(f"| {i} | {r['rule']} | {r['why']} | {r['rows_before']} | {r['rows_after']} | {r['rows_changed']} |")
    return "\n".join(lines)
