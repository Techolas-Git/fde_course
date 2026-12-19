"""You need at least 3 tests. One example to copy the pattern from:"""
from weather import describe


def test_describe_known_code():
    assert describe(63) == "Moderate rain"

# TODO: a misspelled city returns None (hint: monkeypatch requests.get to return a fake reply)
# TODO: a network failure raises WeatherError, not a crash
