"""Pydantic models: the SHAPE we demand from the model.

Pydantic checks types (a date is a real date), allowed values (an Enum), ranges
(party_size 1–40) and patterns (NK-1234). model_json_schema() turns the same class
into the JSON schema we send to the API, so the schema and the check never drift apart.
"""
import re
from datetime import date as Date, time as Time
from enum import Enum
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field, field_validator


class Lang(str, Enum):
    en = "en"
    ml = "ml"              # Malayalam script
    manglish = "manglish"  # Malayalam in English letters


class Intent(str, Enum):
    order_status = "order_status"
    return_ = "return"     # 'return' is a Python keyword, so the member is return_; the VALUE is "return"
    complaint = "complaint"
    other = "other"


class Triage(BaseModel):
    """What the support assistant needs before it answers (M4.11 adds the order-lookup tool)."""
    model_config = ConfigDict(extra="forbid")
    intent: Intent
    order_id: Optional[str] = Field(None, pattern=r"^NK-\d{4}$", description="NK- and 4 digits, or null")
    language: Lang
    needs_human: bool


class Booking(BaseModel):
    """One table booking, pulled out of a customer's message."""
    model_config = ConfigDict(extra="forbid")
    name: Optional[str] = Field(None, min_length=1, max_length=60)
    phone: Optional[str] = Field(None, pattern=r"^[6-9]\d{9}$", description="10-digit Indian mobile, digits only")
    date: Optional[Date] = Field(None, description="YYYY-MM-DD in IST")
    time: Optional[Time] = Field(None, description="24-hour HH:MM in IST")
    party_size: Optional[int] = Field(None, ge=1, le=40)
    language: Lang

    @field_validator("phone", mode="before")
    @classmethod
    def clean_phone(cls, v):
        """Normalise BEFORE validating: '+91 98470 12345' -> '9847012345'. A wrong number still fails."""
        if v is None:
            return v
        digits = re.sub(r"\D", "", str(v))
        if len(digits) == 12 and digits.startswith("91"):
            digits = digits[2:]
        return digits
