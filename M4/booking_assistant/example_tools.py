"""EXAMPLE ONLY: the two booking tools for a made-up restaurant. Your tools follow YOUR scoping doc.

check_availability  read-only. Which tables are free for this date, time and party size?
create_booking      CHANGES data. The loop only runs it after the customer confirms (confirm=...).
                    Safe to run twice: the same name + phone + date + time returns the same booking.

What to copy from here: one job per tool, a strict input schema, clear errors the model
can act on ("NO_TABLES", "BAD_DATE", "CLOSED"), and the database's UNIQUE rule as the
last guard against double booking.
"""
import datetime as dt
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from coursedb import DBError, connect
from llm.tools import Tool

DSN = os.getenv("BOOKING_DB", "postgresql://booking_app:booking_pw_change_me@localhost/booking_demo")
SLOTS = ["12:00", "13:30", "19:00", "20:30"]
CLOSED_DAYS = {"Monday"}                       # a hidden fact the owner told you on the call, say
TODAY = dt.date.fromisoformat(os.getenv("BOOKING_TODAY", "2026-12-01"))
_db = None


def db():
    global _db
    _db = _db or connect(DSN)
    return _db


class BookingError(Exception):
    def __init__(self, code, detail):
        super().__init__(f"{code}: {detail}")


def _check_date(date, slot):
    d = dt.date.fromisoformat(date)
    if d < TODAY:
        raise BookingError("BAD_DATE", f"{date} is in the past. Ask for a future date.")
    if (d - TODAY).days > 60:
        raise BookingError("BAD_DATE", "We take bookings up to 60 days ahead.")
    if d.strftime("%A") in CLOSED_DAYS:
        raise BookingError("CLOSED", f"The restaurant is closed on {d.strftime('%A')}s.")
    if slot not in SLOTS:
        raise BookingError("BAD_TIME", f"Slots are {', '.join(SLOTS)}.")
    return d


def check_availability(date: str, slot: str, party_size: int) -> dict:
    _check_date(date, slot)
    _, rows = db().query(
        "SELECT t.table_id, t.seats FROM dining_tables t WHERE t.seats >= %(n)s AND NOT EXISTS ("
        " SELECT 1 FROM bookings b WHERE b.table_id = t.table_id AND b.booking_date = %(d)s AND b.slot = %(s)s"
        " AND b.status = 'confirmed') ORDER BY t.seats, t.table_id",
        {"n": party_size, "d": date, "s": slot}, read_only=True, timeout_ms=2000)
    if not rows:
        other = [s for s in SLOTS if s != slot]
        raise BookingError("NO_TABLES", f"No table for {party_size} at {slot} on {date}. Offer another slot: {', '.join(other)}.")
    return {"date": date, "slot": slot, "party_size": party_size, "free_tables": len(rows),
            "best_table_seats": int(rows[0][1])}


def create_booking(date: str, slot: str, party_size: int, name: str, phone: str) -> dict:
    _check_date(date, slot)
    _, same = db().query(
        "SELECT booking_id, table_id FROM bookings WHERE phone = %(p)s AND booking_date = %(d)s AND slot = %(s)s",
        {"p": phone, "d": date, "s": slot}, read_only=True)
    if same:                                                    # retry or double click: don't book twice
        return {"booking_id": f"BK-{int(same[0][0]):04d}", "table": int(same[0][1]), "note": "already booked"}
    free = check_availability(date, slot, party_size)
    try:
        _, rows = db().query(
            "INSERT INTO bookings (table_id, booking_date, slot, party_size, name, phone) "
            "SELECT t.table_id, %(d)s, %(s)s, %(n)s, %(nm)s, %(p)s FROM dining_tables t "
            "WHERE t.seats >= %(n)s AND NOT EXISTS (SELECT 1 FROM bookings b WHERE b.table_id = t.table_id "
            "AND b.booking_date = %(d)s AND b.slot = %(s)s) ORDER BY t.seats, t.table_id LIMIT 1 "
            "RETURNING booking_id, table_id",
            {"d": date, "s": slot, "n": party_size, "nm": name, "p": phone}, timeout_ms=2000)
    except DBError as e:                                        # someone took the table a moment ago
        raise BookingError("NO_TABLES", "That table was just taken. Check availability again.") from e
    if not rows:
        raise BookingError("NO_TABLES", "That slot just filled up. Offer another slot.")
    return {"booking_id": f"BK-{int(rows[0][0]):04d}", "table": int(rows[0][1]), "date": date, "slot": slot,
            "party_size": party_size, "best_table_seats": free["best_table_seats"]}


DATE = {"type": "string", "format": "date", "pattern": r"^\d{4}-\d{2}-\d{2}$",
        "description": "YYYY-MM-DD. Work out 'nale' (tomorrow) or 'next Friday' from today's date in the system prompt."}
SLOT = {"type": "string", "enum": SLOTS}
PARTY = {"type": "integer", "minimum": 1, "maximum": 12}

CHECK_AVAILABILITY = Tool(
    "check_availability",
    "Check if a table is free for a date, time slot and party size. Read-only. Use it before offering or making a booking.",
    {"type": "object", "properties": {"date": DATE, "slot": SLOT, "party_size": PARTY},
     "required": ["date", "slot", "party_size"], "additionalProperties": False},
    check_availability)

CREATE_BOOKING = Tool(
    "create_booking",
    "Book a table. CHANGES data: first repeat the date, time, party size and name to the customer and get a YES.",
    {"type": "object", "properties": {"date": DATE, "slot": SLOT, "party_size": PARTY,
                                      "name": {"type": "string", "minLength": 2, "maxLength": 60},
                                      "phone": {"type": "string", "pattern": "^[6-9][0-9]{9}$"}},
     "required": ["date", "slot", "party_size", "name", "phone"], "additionalProperties": False},
    create_booking, read_only=False)
