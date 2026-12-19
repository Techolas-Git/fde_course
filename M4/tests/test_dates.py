from datetime import date, datetime, time

from structured import Booking
from structured.dates import IST, booking_problems, resolve_day

MON = date(2026, 12, 14)


def test_relative_words():
    assert resolve_day("nale", MON) == date(2026, 12, 15)
    assert resolve_day("മറ്റന്നാൾ", MON) == date(2026, 12, 16)
    assert resolve_day("Shaniyazhcha", MON) == date(2026, 12, 19)
    assert resolve_day("monday", MON) == date(2026, 12, 21)      # the NEXT Monday, not today


def test_problems_found():
    past = Booking(date=date(2026, 12, 1), time=time(20), party_size=2, language="en")
    assert any("past" in p for p in booking_problems(past, MON))
    far = Booking(date=date(2027, 12, 15), time=time(20), party_size=2, language="en")
    assert any("check the year" in p for p in booking_problems(far, MON))
    gone = Booking(date=MON, time=time(9), party_size=2, language="en")
    now = datetime(2026, 12, 14, 18, 0, tzinfo=IST)
    assert any("already passed" in p for p in booking_problems(gone, MON, now))
