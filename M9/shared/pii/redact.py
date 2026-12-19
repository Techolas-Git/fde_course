"""Find and redact Indian personal data (M8.15) BEFORE text reaches logs, traces or a third-party model.

    from pii.redact import redact, find
    redact("Call me on 98470 12345, PAN ABCDE1234F")  ->  "Call me on [phone], PAN [PAN]"

Patterns: Aadhaar (12 digits, first digit 2-9, Verhoeff checksum), PAN, Indian mobile numbers, email, UPI IDs,
IFSC codes, bank account numbers (9-18 digits after 'account' / 'a/c'), and names after 'my name is' or an
honorific. Code catches the shapes; names in free text need a small NER model or an LLM check (★, VERIFY).
Every number in the course is MADE UP. A valid checksum doesn't make a number real.
"""
import re

# Verhoeff tables (the checksum Aadhaar uses)
_D = [[0, 1, 2, 3, 4, 5, 6, 7, 8, 9], [1, 2, 3, 4, 0, 6, 7, 8, 9, 5], [2, 3, 4, 0, 1, 7, 8, 9, 5, 6],
      [3, 4, 0, 1, 2, 8, 9, 5, 6, 7], [4, 0, 1, 2, 3, 9, 5, 6, 7, 8], [5, 9, 8, 7, 6, 0, 4, 3, 2, 1],
      [6, 5, 9, 8, 7, 1, 0, 4, 3, 2], [7, 6, 5, 9, 8, 2, 1, 0, 4, 3], [8, 7, 6, 5, 9, 3, 2, 1, 0, 4],
      [9, 8, 7, 6, 5, 4, 3, 2, 1, 0]]
_P = [[0, 1, 2, 3, 4, 5, 6, 7, 8, 9], [1, 5, 7, 6, 2, 8, 3, 0, 9, 4], [5, 8, 0, 3, 7, 9, 6, 1, 4, 2],
      [8, 9, 1, 6, 0, 4, 3, 5, 2, 7], [9, 4, 5, 3, 1, 2, 6, 8, 7, 0], [4, 2, 8, 6, 5, 7, 3, 9, 0, 1],
      [2, 7, 9, 3, 8, 0, 6, 4, 1, 5], [7, 0, 4, 6, 9, 1, 3, 2, 5, 8]]
_INV = [0, 4, 3, 2, 1, 5, 6, 7, 8, 9]


def verhoeff_ok(number):
    """True if the digits pass the Verhoeff check (exercise E17)."""
    c = 0
    for i, ch in enumerate(reversed(re.sub(r"\D", "", number))):
        c = _D[c][_P[i % 8][int(ch)]]
    return c == 0


def verhoeff_digit(number):
    c = 0
    for i, ch in enumerate(reversed(re.sub(r"\D", "", number))):
        c = _D[c][_P[(i + 1) % 8][int(ch)]]
    return str(_INV[c])


UPI_HANDLES = "okaxis|okhdfcbank|okicici|oksbi|ybl|ibl|axl|paytm|upi|apl|fbl|kotak|icici|sbi|hdfcbank|axisbank"
RULES = [  # (label, pattern) in the order they are applied
    ("UPI", re.compile(rf"\b[\w.-]{{2,}}@(?:{UPI_HANDLES})\b", re.I)),
    ("email", re.compile(r"\b[\w.+-]+@[\w-]+\.[\w.-]+\b")),
    ("IFSC", re.compile(r"\b[A-Z]{4}0[A-Z0-9]{6}\b")),
    ("PAN", re.compile(r"\b[A-Z]{3}[PCHABGJLFT][A-Z]\d{4}[A-Z]\b")),
    ("account", re.compile(r"(?i)(?:account|a/c|acct)(?:\s*(?:no\.?|number|is|:|#))*\s*(\d{9,18})\b")),
    ("Aadhaar", re.compile(r"(?<!\d)[2-9]\d{3}[\s-]?\d{4}[\s-]?\d{4}(?!\d)")),
    ("phone", re.compile(r"(?<!\d)(?:\+?91[\s-]?|0)?[6-9]\d{4}[\s-]?\d{5}(?!\d)")),
    ("name", re.compile(r"(?:(?i:my name is|i am|this is)\s+|\b(?:Mr|Mrs|Ms|Dr|Shri|Smt)\.?\s+)([A-Z][a-z]+(?:\s[A-Z][a-z]+)?)")),
]


def find(text):
    """-> list of (label, matched text). Aadhaar-shaped numbers count only if the checksum passes."""
    out = []
    for label, rx in RULES:
        for m in rx.finditer(text or ""):
            val = m.group(1) if m.groups() else m.group(0)
            if label == "Aadhaar" and not verhoeff_ok(val):
                continue
            out.append((label, val))
    return out


def redact(text):
    """Replace every finding with [label]. Run it before logging, tracing or sending text to a model provider."""
    if not text:
        return text
    for label, val in sorted(find(text), key=lambda x: -len(x[1])):
        text = text.replace(val, f"[{label}]")
    return text
