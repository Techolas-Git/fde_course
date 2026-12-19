from decimal import Decimal as D
from alert import crossed


def test_crossing_up_fires():
    assert crossed(D("88.90"), D("89.10"), D("89.00")) is True


def test_staying_above_does_not_fire_again():
    assert crossed(D("89.20"), D("89.40"), D("89.00")) is False


def test_staying_below_does_not_fire():
    assert crossed(D("88.10"), D("88.50"), D("89.00")) is False


def test_first_ever_rate_above_fires():
    assert crossed(None, D("89.50"), D("89.00")) is True
