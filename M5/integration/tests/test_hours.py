import datetime as dt
from lead_flow.hours import is_open, next_open, IST

t = lambda s: dt.datetime.fromisoformat(s).replace(tzinfo=IST)


def test_open_and_closed():
    assert is_open(t("2026-12-08T10:42:00"))          # Tue morning
    assert is_open(t("2026-12-08T17:59:00"))
    assert not is_open(t("2026-12-08T18:00:00"))      # 6 PM sharp is closed
    assert not is_open(t("2026-12-13T11:00:00"))      # Sunday


def test_next_open():
    assert next_open(t("2026-12-08T23:58:00")) == t("2026-12-09T09:00:00")
    assert next_open(t("2026-12-09T08:10:00")) == t("2026-12-09T09:00:00")
    assert next_open(t("2026-12-12T19:20:00")) == t("2026-12-14T09:00:00")  # Sat night -> Mon
    assert next_open(dt.datetime(2026, 12, 8, 16, 30, tzinfo=dt.timezone.utc)) == t("2026-12-09T09:00:00")  # 22:00 IST
