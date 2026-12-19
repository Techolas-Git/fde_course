"""The receipt schema catches mistakes before they reach the database."""
import os
import sys

import pytest
from pydantic import ValidationError

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from multimodal.receipt_schema import Receipt

OK = {"merchant": "Kayal Mart", "date": "2026-11-03", "items": [{"name": "Rice", "qty": 1, "amount": 340}],
      "gst": 17, "total": 357, "payment_mode": "UPI"}


def test_good_receipt():
    assert Receipt.model_validate(OK).total == 357


def test_total_must_add_up():
    with pytest.raises(ValidationError, match="items \\+ GST"):
        Receipt.model_validate(dict(OK, total=1357))


def test_unknown_payment_mode_rejected():
    with pytest.raises(ValidationError):
        Receipt.model_validate(dict(OK, payment_mode="Bitcoin"))
