"""The receipt we want out of every photo or PDF, as a Pydantic model (structured outputs, M4.07).

The model fills this in; Pydantic CHECKS it. A reply that breaks a rule is rejected
and retried once with the error message, then fails clearly (the M4.07 pattern).
"""
import datetime as dt
from typing import List, Literal, Optional

from pydantic import BaseModel, Field, field_validator, model_validator


class Item(BaseModel):
    name: str = Field(min_length=1, max_length=80)
    qty: int = Field(ge=1, le=999)
    amount: float = Field(ge=0, description="line total in rupees")


class Receipt(BaseModel):
    merchant: str = Field(min_length=2, max_length=120)
    date: dt.date                                   # ISO: 2026-11-03 (Indian receipts print 03/11/2026)
    receipt_no: Optional[str] = None
    items: List[Item] = Field(min_length=1)
    gst: Optional[float] = Field(default=None, ge=0, description="null if the receipt shows no GST line")
    total: float = Field(gt=0)
    payment_mode: Literal["Cash", "UPI", "Card", "Unknown"] = "Unknown"

    @field_validator("date")
    @classmethod
    def not_in_future(cls, v):
        if v > dt.date(2026, 12, 31):
            raise ValueError("date is in the future: check day/month order (Indian receipts are DD/MM/YYYY)")
        return v

    @model_validator(mode="after")
    def total_adds_up(self):
        items = round(sum(i.amount for i in self.items) + (self.gst or 0), 2)
        if abs(items - self.total) > 1.0:            # ₹1 tolerance for rounding
            raise ValueError(f"items + GST = {items:.2f} but total = {self.total:.2f}: re-read the numbers")
        return self


RECEIPT_SCHEMA = Receipt.model_json_schema()
