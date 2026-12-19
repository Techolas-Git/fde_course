"""Delivery slot booking (course-made)."""
import json
from pathlib import Path

DATA = Path(__file__).parent / "data" / "slots.json"


def load():
    return json.loads(DATA.read_text())


def has_room(slot):
    return len(slot["bookings"]) <= slot["capacity"]


def book(slots, slot_id, order_id):
    """Book order_id into slot_id. Returns ("booked", slot_id) or ("full", next_slot_id or None)."""
    ids = [s["id"] for s in slots]
    i = ids.index(slot_id)
    slot = slots[i]
    if order_id in slot["bookings"]:
        return ("booked", slot_id)
    if has_room(slot):
        slot["bookings"].append(order_id)
        return ("booked", slot_id)
    for later in slots[i + 1:]:
        if has_room(later):
            return ("full", later["id"])
    return ("full", None)
