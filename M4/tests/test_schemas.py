import pytest
from pydantic import ValidationError

from structured import Booking, Triage


def test_phone_is_normalised_then_checked():
    b = Booking.model_validate({"phone": "+91 94460 55210", "language": "en"})
    assert b.phone == "9446055210"
    with pytest.raises(ValidationError):
        Booking.model_validate({"phone": "94460 5521", "language": "en"})     # 9 digits


def test_party_size_range_and_types():
    assert Booking.model_validate({"party_size": "4", "language": "en"}).party_size == 4   # lax: "4" -> 4
    for bad in (0, 41, "four"):
        with pytest.raises(ValidationError):
            Booking.model_validate({"party_size": bad, "language": "en"})


def test_extra_keys_and_bad_enum_rejected():
    with pytest.raises(ValidationError):
        Booking.model_validate({"language": "en", "table": 5})
    with pytest.raises(ValidationError):
        Triage.model_validate({"intent": "refund", "order_id": None, "language": "en", "needs_human": False})


def test_order_id_pattern():
    ok = {"intent": "order_status", "language": "en", "needs_human": False}
    assert Triage.model_validate({**ok, "order_id": "NK-1042"}).order_id == "NK-1042"
    with pytest.raises(ValidationError):
        Triage.model_validate({**ok, "order_id": "NK1042"})
