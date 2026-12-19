import pytest
from crm.phone import to_e164_in


@pytest.mark.parametrize("raw", ["98470 00012", "+91-98470-00012", "09847000012", "919847000012", "0091 98470 00012", " +91 98470 00012 "])
def test_formats_match(raw):
    assert to_e164_in(raw) == "+919847000012"


@pytest.mark.parametrize("raw", ["12345", "+1 415 555 0100", "", None, "5847000012", "98470000123"])
def test_rejects(raw):
    assert to_e164_in(raw) is None
