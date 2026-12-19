"""Dates and times in messages: always IST, always with the year.

The model turns 'nale vaikunneram 7 manikku' into 2026-12-15 19:00 because we put
TODAY'S DATE and the time zone in the prompt. Python then checks the answer makes sense.
"""
from datetime import date, datetime, time, timedelta
from zoneinfo import ZoneInfo

IST = ZoneInfo("Asia/Kolkata")

RELATIVE = {"today": 0, "innu": 0, "ഇന്ന്": 0,
            "tomorrow": 1, "nale": 1, "naale": 1, "നാളെ": 1,
            "mattannal": 2, "മറ്റന്നാൾ": 2}
WEEKDAYS = {  # English, Manglish, Malayalam -> Monday=0
    "monday": 0, "tingalazhcha": 0, "തിങ്കളാഴ്ച": 0,
    "tuesday": 1, "chovvazhcha": 1, "ചൊവ്വാഴ്ച": 1,
    "wednesday": 2, "budhanazhcha": 2, "ബുധനാഴ്ച": 2,
    "thursday": 3, "vyazhazhcha": 3, "വ്യാഴാഴ്ച": 3,
    "friday": 4, "velliyazhcha": 4, "വെള്ളിയാഴ്ച": 4,
    "saturday": 5, "shaniyazhcha": 5, "ശനിയാഴ്ച": 5,
    "sunday": 6, "njayarazhcha": 6, "ഞായറാഴ്ച": 6,
}


def now_ist():
    return datetime.now(IST)


def today_ist():
    """'Today' for the customer in Kerala, even if the server runs on UTC."""
    return now_ist().date()


def resolve_day(word, today):
    """'nale' -> tomorrow's date; 'saturday' -> the NEXT Saturday after today (never today)."""
    w = word.strip().lower()
    if w in RELATIVE:
        return today + timedelta(days=RELATIVE[w])
    if w in WEEKDAYS:
        ahead = (WEEKDAYS[w] - today.weekday()) % 7 or 7
        return today + timedelta(days=ahead)
    raise ValueError(f"unknown day word {word!r}")


def booking_problems(b, today, now=None):
    """Business checks the schema can't do. Returns a list of plain-English problems."""
    out = []
    if b.date is not None:
        if b.date < today:
            out.append(f"date {b.date} is in the past")
        if (b.date - today).days > 90:
            out.append(f"date {b.date} is more than 90 days away: check the year")
        if now is not None and b.date == today and b.time is not None and b.time <= now.time():
            out.append(f"time {b.time:%H:%M} today has already passed")
    for f in ("date", "time", "party_size"):
        if getattr(b, f) is None:
            out.append(f"{f} missing: ask the customer")
    return out
