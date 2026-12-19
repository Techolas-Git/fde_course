"""Tests for the cleaning rules. Run from the F3 folder:  python -m pytest -q"""
import math

import pandas as pd
import pytest

from cleaning.house_clean import (price_to_rupees, area_to_sqft, standardise_locality, standardise_city,
                                  parse_indian_date, normalise_phone, blank_impossible, drop_near_duplicates)


@pytest.mark.parametrize("text, rupees", [
    ("85 lakh", 85_00_000), ("85 L", 85_00_000), ("1.25 Cr", 1_25_00_000),
    ("₹ 92,50,000", 92_50_000), ("9250000", 92_50_000), (85.5, 85_50_000),
])
def test_price_to_rupees(text, rupees):
    assert price_to_rupees(text) == rupees


def test_price_missing_stays_missing():
    assert math.isnan(price_to_rupees(float("nan")))


def test_price_unknown_text_raises():
    with pytest.raises(ValueError):
        price_to_rupees("call agent")


def test_area_units():
    assert area_to_sqft("1250 sqft") == 1250
    assert area_to_sqft("116 sq m") == 1249          # 116 × 10.764 = 1248.6 → 1249
    assert math.isnan(area_to_sqft("NA"))


def test_locality_spellings_map_to_one_name():
    for s in ["Edapally", "Edappally ", "edapalli", "EDAPPALLY"]:
        assert standardise_locality(s) == "Edappally"


def test_unknown_locality_is_not_silently_kept():
    with pytest.raises(KeyError):
        standardise_locality("Marine Drive")


def test_city_variants():
    assert {standardise_city(c) for c in ["Cochin", "EKM", " kochi", "Ernakulam"]} == {"Kochi"}


@pytest.mark.parametrize("text", ["03/04/2025", "2025-04-03", "03-Apr-2025", "03.04.2025", "April 03, 2025"])
def test_indian_dates_are_day_first(text):
    assert parse_indian_date(text) == pd.Timestamp("2025-04-03")   # 3 April, never 4 March


def test_phone_formats():
    for s in ["+91 98470 12345", "9847012345", "098470-12345", "+91-9847012345"]:
        assert normalise_phone(s) == "+91 98470 12345"


def test_impossible_values_become_missing_but_row_stays():
    df = pd.DataFrame({"bhk": [2, 0, 25, 3]})
    out, n = blank_impossible(df, "bhk", 1, 10)
    assert n == 2 and len(out) == 4
    assert out["bhk_was_impossible"].tolist() == [False, True, True, False]


def test_near_duplicates_keep_first():
    row = dict(locality="Kaloor", bhk=2, area_sqft=1100.0, price_rupees=72_00_000, listed_on=pd.Timestamp("2025-05-01"))
    df = pd.DataFrame([dict(row, listing_id="KH-0001"), dict(row, listing_id="KH-0900"), dict(row, listing_id="KH-0002", bhk=3)])
    out, dropped = drop_near_duplicates(df)
    assert dropped == ["KH-0900"] and len(out) == 2
