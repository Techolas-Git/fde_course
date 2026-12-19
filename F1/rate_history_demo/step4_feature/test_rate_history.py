"""Demo step 4 (F1.14): tests for RateHistory, plus 3 new ones for average_last(). Run in this folder: pytest -v"""
import json

import pytest

from rate_history import RateHistory


def history_with(tmp_path, rows):
    """Write rows to a temporary file and return a loaded RateHistory."""
    path = tmp_path / "history.json"
    path.write_text(json.dumps(rows))
    history = RateHistory(path)
    history.load()
    return history


def test_add_new_day(tmp_path):
    history = history_with(tmp_path, [])
    assert history.add("2026-12-01", 84.47, 0.9412) is True
    assert history.latest()["INR"] == 84.47


def test_same_day_is_not_added_twice(tmp_path):
    history = history_with(tmp_path, [])
    history.add("2026-12-01", 84.47, 0.9412)
    assert history.add("2026-12-01", 84.47, 0.9412) is False
    assert len(history.rows) == 1


def test_above_limit(tmp_path):
    history = history_with(tmp_path, [
        {"date": "2026-11-29", "base": "USD", "INR": 84.35, "EUR": 0.9425},
        {"date": "2026-11-30", "base": "USD", "INR": 84.20, "EUR": 0.9420},
    ])
    days = history.above(84.30)
    assert len(days) == 1
    assert days[0]["date"] == "2026-11-29"


def test_negative_rate_raises(tmp_path):
    history = history_with(tmp_path, [])
    with pytest.raises(ValueError):
        history.add("2026-12-02", -84.31, 0.9398)


def test_missing_file_is_empty(tmp_path):
    history = RateHistory(tmp_path / "nothing_here.json")
    history.load()
    assert history.rows == []
    assert history.latest() is None


def test_broken_file_is_empty(tmp_path):
    path = tmp_path / "broken.json"
    path.write_text('[{"date": "2026-11-28",')
    history = RateHistory(path)
    history.load()
    assert history.rows == []


def test_save_and_load_round_trip(tmp_path):
    history = history_with(tmp_path, [])
    history.add("2026-12-01", 84.47, 0.9412)
    history.save()
    again = RateHistory(history.path)
    again.load()
    assert again.rows == history.rows


def test_average_last_uses_only_recent_days(tmp_path):
    history = history_with(tmp_path, [])
    for day, inr in [("2026-11-28", 80.00), ("2026-11-29", 84.00), ("2026-11-30", 86.00)]:
        history.add(day, inr, 0.94)
    assert history.average_last(2) == 85.0


def test_average_last_with_fewer_days_than_asked(tmp_path):
    history = history_with(tmp_path, [])
    history.add("2026-12-01", 84.47, 0.9412)
    assert history.average_last(7) == 84.47


def test_average_last_of_empty_history_is_none(tmp_path):
    history = history_with(tmp_path, [])
    assert history.average_last(7) is None
