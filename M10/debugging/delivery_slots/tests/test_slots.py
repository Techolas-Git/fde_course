import copy
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from slots import load, book

def fresh():
    return copy.deepcopy(load())

def test_book_into_free_slot():
    s = fresh(); assert book(s, "MON-14", "O9") == ("booked", "MON-14")

def test_last_place_can_be_booked():
    s = fresh(); assert book(s, "MON-10", "O9") == ("booked", "MON-10")

def test_full_slot_refuses():
    s = fresh(); assert book(s, "MON-12", "O9") == ("full", "MON-14")

def test_slot_fills_up_then_refuses():
    s = fresh(); book(s, "MON-10", "O8"); assert book(s, "MON-10", "O9") == ("full", "MON-14")

def test_rebooking_same_order_is_fine():
    s = fresh(); assert book(s, "MON-12", "O3") == ("booked", "MON-12")

def test_nothing_later_with_room():
    s = fresh(); assert book(s, "MON-16", "O9") == ("full", None)
