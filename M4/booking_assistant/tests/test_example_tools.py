"""Tests for the EXAMPLE booking tools. Write the same kinds of test for YOUR tools.
    sudo -u postgres psql -f booking_assistant/example_schema.sql   (fresh database first)
    python3 -m pytest booking_assistant/tests -q
"""
import os
import sys

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from booking_assistant.example_tools import (CREATE_BOOKING, BookingError, check_availability, create_booking)
from llm.tool_loop import run_tool
from llm.tools import ToolCall



def _db_ready():
    try:
        from booking_assistant.example_tools import DSN
        from coursedb import connect
        connect(DSN).query("SELECT 1")
        return True
    except Exception:
        return False


# These tests need the booking_demo database. Without it they are SKIPPED (not failed), so pytest stays
# green in the units before M4.12. Set it up with: sudo -u postgres psql -f booking_assistant/example_schema.sql
needs_db = pytest.mark.skipif(not _db_ready(), reason="needs the booking_demo database (see M4/README.md)")

ARGS = dict(date="2026-12-04", slot="19:00", party_size=4, name="Neethu Joseph", phone="9847098470")


@needs_db
def test_availability_for_a_free_slot():
    out = check_availability("2026-12-04", "19:00", 4)
    assert out["free_tables"] >= 1 and out["best_table_seats"] == 4


def test_past_date_is_refused():
    with pytest.raises(BookingError, match="BAD_DATE"):
        check_availability("2026-11-20", "19:00", 2)


def test_closed_on_monday():
    with pytest.raises(BookingError, match="CLOSED"):
        check_availability("2026-12-07", "19:00", 2)               # 7 Dec 2026 is a Monday


def test_booking_needs_confirmation():
    res = run_tool(CREATE_BOOKING, ToolCall("c1", "create_booking", ARGS), confirm=None)
    assert res.is_error and "NEEDS_CONFIRMATION" in res.content


@needs_db
def test_same_booking_twice_is_one_booking():
    first = create_booking(**ARGS)
    again = create_booking(**ARGS)
    assert first["booking_id"] == again["booking_id"] and again["note"] == "already booked"


@needs_db
def test_no_tables_for_twelve_when_the_big_table_is_taken():
    create_booking(date="2026-12-05", slot="20:30", party_size=8, name="Big Family", phone="9895012345")
    with pytest.raises(BookingError, match="NO_TABLES"):
        check_availability("2026-12-05", "20:30", 7)


def test_bad_phone_is_rejected_by_the_schema():
    bad = dict(ARGS, phone="12345")
    res = run_tool(CREATE_BOOKING, ToolCall("c2", "create_booking", bad), confirm=lambda c: True)
    assert res.is_error and "INVALID_ARGUMENTS" in res.content
