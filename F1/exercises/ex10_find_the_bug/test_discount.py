import pytest

from discount import final_price


def test_no_coupon_means_full_price():
    assert final_price(500) == 500


def test_student_coupon_takes_20_percent_off():
    assert final_price(500, "STUDENT20") == 400


def test_unknown_coupon_raises():
    with pytest.raises(ValueError):
        final_price(500, "FREE100")
