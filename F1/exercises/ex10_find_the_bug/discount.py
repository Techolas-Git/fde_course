"""F1.13 · Exercise 10 (homework): one test in test_discount.py fails. Find the bug HERE and fix it.
Do not change the tests."""

COUPONS = {"STUDENT20": 20, "ONAM10": 10}   # percent off


def final_price(price, coupon=None):
    """Price after the coupon. Unknown coupons raise ValueError."""
    if coupon is None:
        return price
    if coupon not in COUPONS:
        raise ValueError(f"unknown coupon {coupon}")
    percent = COUPONS[coupon]
    return price * percent / 100
