"""Normalise Indian mobile numbers to +91XXXXXXXXXX (the M5 rule)."""
import re


def normalise_phone(raw):
    """'98470 12345', '+91-98470-12345', '0919847012345', '919847012345' -> '+919847012345'. Bad input -> None."""
    if not raw:
        return None
    digits = re.sub(r"\D", "", str(raw))
    if digits.startswith("0"):
        digits = digits.lstrip("0")
    if len(digits) == 12 and digits.startswith("91"):
        digits = digits[2:]
    if len(digits) == 10 and digits[0] in "6789":
        return "+91" + digits
    return None
