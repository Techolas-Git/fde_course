import sys
from pathlib import Path
import pytest
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from refunds import refund

def test_full_refund_far_ahead():
    assert refund(7000, "2027-01-01", "2027-03-01") == 7000

def test_exactly_30_days_is_full():
    assert refund(7000, "2027-02-01", "2027-03-03") == 7000

def test_half_refund():
    assert refund(7001, "2027-02-20", "2027-03-01") == 3500

def test_no_refund_last_minute():
    assert refund(7000, "2027-02-27", "2027-03-01") == 0

def test_after_check_in_is_an_error():
    with pytest.raises(ValueError):
        refund(7000, "2027-03-02", "2027-03-01")
