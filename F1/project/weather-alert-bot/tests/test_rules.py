"""At least 4 tests: the alert rule, and the database functions using a TEMP table (see the demo's tests)."""
from rules import alert_reasons


def test_normal_day_no_alert():
    assert alert_reasons(40, 31.8) == []

# TODO: heavy rain alerts; heat alerts; exactly-at-the-limit; add/remove subscriber with a TEMP table
