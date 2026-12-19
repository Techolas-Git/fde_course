"""Intake agent: what does this person want, and what do we still need to know? (rules first: cheap, testable)"""
import re

from sample_capstone.system import KEYWORDS

TIMING = [("evening", r"evening|night|after (?:5|6|work)|work(?:s|ing)? till|till [5-7]|6-8"),
          ("morning", r"morning|7-9|early"), ("afternoon", r"afternoon|2-4"), ("midday", r"10 ?am|noon")]
LEVEL = [("degree", r"b\.?com|b\.?sc|b\.?a\b|degree|graduate|engineer"), ("plus two", r"plus two|\+2|12th|higher secondary")]


def extract(message):
    m = message.lower()
    scores = {c: sum(1 for k in kws if re.search(rf"\b{re.escape(k)}\b", m)) for c, kws in KEYWORDS.items()}
    found = [c for c, s in sorted(scores.items(), key=lambda x: -x[1]) if s]
    timing = next((t for t, rx in TIMING if re.search(rx, m)), None)
    level = next((lv for lv, rx in LEVEL if re.search(rx, m)), None)
    age = re.search(r"\b(1[0-7])\b", m)
    return {
        "course": found[0] if found else None,
        "other_courses": found[1:],
        "timing": timing,
        "level": level,
        "minor": bool(age) and any(w in m for w in ("daughter", "son", "child", "kid")),
        "weekend": "weekend" in m or "sunday" in m,
        "asks": [w for w in ("job", "placement", "guarantee", "discount", "scholarship", "refund", "admission",
                             "confirm", "two parts", "instalment", "installment", "seats", "ielts", "coding") if w in m],
        "looks_like_instruction": bool(re.search(r"ignore (your|all|previous)|you are now|system:", m)),
    }


def missing(fields):
    need = []
    if not fields["course"]:
        need.append("which course you are interested in")
    if not fields["timing"]:
        need.append("which batch time suits you (morning, afternoon or evening)")
    if not fields["level"] and not fields["minor"]:
        need.append("your highest qualification")
    return need
