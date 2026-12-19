"""M7.21 · Pulling booking details out of what the caller said (given to you: the lab is the conversation).

    parse("table for four on saturday at 8 pm")  ->  {"day": "saturday", "time": "8 pm", "people": 4}

Works on English and common Manglish ("naalu peru", "ettu manikku"). Speech-to-text gets numbers wrong, which is
exactly why the bot must read the details back and wait for a yes.
"""
import re

from voice.wer import NUMBER_WORDS, DAYS

PEOPLE = re.compile(r"(?i)\b(?:for|table for|party of)\s+(\w+)|\b(\w+)\s+(?:people|persons|guests|peru|aalukal)\b")
TIME = re.compile(r"(?i)\b(\d{1,2}|\w+)(?:[:.](\d{2}))?\s*(am|pm|manikku|mani)\b")


def num(word):
    if word is None:
        return None
    w = word.lower()
    return int(w) if w.isdigit() else NUMBER_WORDS.get(w)


def parse(text):
    t = text.lower()
    out = {}
    day = next((d for d in DAYS if re.search(rf"\b{d}\b", t)), None)
    if day:
        out["day"] = day
    m = next((m for m in TIME.finditer(t) if num(m.group(1))), None)     # 'venam' ends in 'am' too: skip non-numbers
    if m:
        h, mins, suffix = num(m.group(1)), m.group(2), m.group(3)
        suffix = "pm" if suffix in ("manikku", "mani") and h < 11 else suffix     # dinner bookings: 'ettu manikku' = 8 pm
        out["time"] = f"{h}{':' + mins if mins else ''} {suffix}"
    m = PEOPLE.search(t)
    if m:
        n = num(m.group(1) or m.group(2))
        if n:
            out["people"] = n
    return out


YES = re.compile(r"(?i)\b(yes|yeah|correct|right|ok|okay|sure|book it|sari|aam|shari)\b")
NO = re.compile(r"(?i)\b(no|wrong|change|not)\b")
REPEAT = re.compile(r"(?i)\b(repeat|again|sorry|what|pardon)\b")
PERSON = re.compile(r"(?i)\b(person|human|staff|manager|someone)\b")
