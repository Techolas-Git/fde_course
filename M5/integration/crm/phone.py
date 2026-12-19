"""Normalise Indian mobile numbers to E.164 (+91 and 10 digits) so CRM upserts match.

    98470 00012, +91-98470-00012, 09847000012, 919847000012, 0091 98470 00012  ->  +919847000012
"""
import re


def to_e164_in(raw):
    """Return '+91XXXXXXXXXX' for a valid Indian mobile number, else None."""
    if raw is None:
        return None
    digits = re.sub(r"\D", "", str(raw))
    if digits.startswith("0091"):
        digits = digits[4:]
    elif len(digits) == 12 and digits.startswith("91"):
        digits = digits[2:]
    elif len(digits) == 11 and digits.startswith("0"):
        digits = digits[1:]
    if len(digits) == 10 and digits[0] in "6789":
        return "+91" + digits
    return None


if __name__ == "__main__":
    for s in ["98470 00012", "+91-98470-00012", "09847000012", "919847000012", "0091 98470 00012", "12345", "+1 415 555 0100"]:
        print(f"{s!r:22} -> {to_e164_in(s)}")
