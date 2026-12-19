"""Two public examples. The reviewers run more, hidden cases."""
import json
from pathlib import Path
from app.core import parse_enquiry, check

DATA = Path(__file__).resolve().parents[1] / "data"   # copy the brief's data/ folder into your repo root


def test_parse_style_1():
    e = parse_enquiry((DATA / "enquiries" / "E01.txt").read_text())
    assert e["guests"] == 3 and e["check_in"] == "2027-03-20" and e["home"] == "H1"


def test_booked_dates_are_unavailable():
    homes = json.loads((DATA / "homes.json").read_text()); bookings = json.loads((DATA / "bookings.json").read_text())
    e = parse_enquiry((DATA / "enquiries" / "E02.txt").read_text())
    assert "unavailable" in check(e, homes, bookings, "2027-02-15")
