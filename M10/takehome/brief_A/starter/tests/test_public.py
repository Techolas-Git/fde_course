"""Two public examples. The reviewers run more, hidden cases."""
import csv
from pathlib import Path
from app.core import parse_invoice, check

DATA = Path(__file__).resolve().parents[1] / "data"   # copy the brief's data/ folder into your repo root


def test_parse_format_1():
    inv = parse_invoice((DATA / "invoices" / "inv01.txt").read_text())
    assert inv["supplier"] == "Ambalakara Cement Depot" and inv["invoice_no"] == "ACD-2201"
    assert inv["date"] == "2027-01-05" and inv["total"] == inv["subtotal"] + inv["gst"]


def test_unknown_supplier_is_flagged():
    sup = list(csv.DictReader(open(DATA / "suppliers.csv")))
    inv = parse_invoice((DATA / "invoices" / "inv08.txt").read_text())
    assert any(i["kind"] == "unknown_supplier" for i in check([inv], sup, "2027-02-15"))
