"""Cancellation refunds (course-made policy)."""
from datetime import date

TIERS = [(30, 100), (7, 50), (0, 0)]   # (at least this many days before check-in, refund %)


def days_before(cancelled_on, check_in):
    return (date.fromisoformat(check_in) - date.fromisoformat(cancelled_on)).days


def refund(paid, cancelled_on, check_in):
    d = days_before(cancelled_on, check_in)
    if d < 0:
        raise ValueError("cancelled after check-in")
    for min_days, pct in sorted(TIERS):
        if d >= min_days:
            return paid * pct // 100
    return 0
