"""Database tests. They use a TEMPORARY table: it hides the real `rates` table for this
connection only, and disappears when the connection closes, so real data is never touched."""
from datetime import datetime
from decimal import Decimal as D
import pytest
from db import get_conn
from rate_history import RateHistory


@pytest.fixture
def history():
    conn = get_conn()
    conn.execute("CREATE TEMP TABLE rates (id SERIAL PRIMARY KEY, currency TEXT NOT NULL, "
                 "rate NUMERIC(10,4) NOT NULL, fetched_at TIMESTAMP NOT NULL DEFAULT now())")
    yield RateHistory(conn, "INR")
    conn.close()


def test_empty_history_has_no_latest(history):
    assert history.latest() is None


def test_latest_is_newest(history):
    history.add(88.5, datetime(2026, 12, 1, 7, 0))
    history.add(89.2, datetime(2026, 12, 2, 7, 0))
    assert history.latest() == D("89.2000")


def test_above_counts(history):
    for r in (88.0, 89.5, 90.1):
        history.add(r)
    assert history.above(89) == 2


def test_negative_rate_rejected(history):
    with pytest.raises(ValueError):
        history.add(-1)
