"""Nila Kart support tools (M4.11–M4.13 demo). Each tool does ONE job.

get_order     read-only. Looks up one order by its number. Never returns the phone number.
start_return  CHANGES data. Runs only after the customer confirms (the loop enforces it).
              Safe to run twice: a second call returns the same return, it doesn't make another.
"""
import datetime as dt
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from coursedb import DBError, connect
from llm.tools import Tool

DSN = os.getenv("NILAKART_DB", "postgresql://support_app:support_pw_change_me@localhost/nilakart")
TODAY = dt.date.fromisoformat(os.getenv("NILA_TODAY", "2026-12-01"))   # fixed so class output is repeatable
RETURN_DAYS = 7
_db = None


def db():
    global _db
    _db = _db or connect(DSN)
    return _db


class NotFound(Exception):
    pass


def get_order(order_id: str) -> dict:
    cols, rows = db().query(
        "SELECT order_id, city, items, amount_inr, payment, status, placed_on, delivered_on "
        "FROM orders WHERE order_id = %(oid)s", {"oid": order_id}, timeout_ms=2000, read_only=True)
    if not rows:
        raise NotFound(f"No order {order_id}. Ask the customer to check the number in their confirmation SMS.")
    o = dict(zip(cols, rows[0]))
    o["amount_inr"] = int(o["amount_inr"])
    o = {k: (str(v) if v not in (None, "") else None) if k in ("placed_on", "delivered_on") else v for k, v in o.items()}
    if o["status"] == "delivered":
        days = (TODAY - dt.date.fromisoformat(o["delivered_on"])).days
        o["days_since_delivery"] = days
        o["return_window_open"] = days <= RETURN_DAYS
    return o


def start_return(order_id: str, reason: str, evidence: str = "") -> dict:
    o = get_order(order_id)
    if o["status"] != "delivered":
        raise ValueError(f"Order {order_id} is '{o['status']}', not delivered. Returns start after delivery.")
    if not o["return_window_open"]:
        raise ValueError(f"Order {order_id} was delivered {o['days_since_delivery']} days ago. "
                         f"The return window is {RETURN_DAYS} days; offer human support instead.")
    cols, rows = db().query(                       # already returned? give back the same return, don't add one
        "WITH ins AS (INSERT INTO returns (order_id, reason, evidence) VALUES (%(oid)s, %(r)s, %(e)s) "
        "             ON CONFLICT (order_id) DO NOTHING RETURNING return_id, order_id, status) "
        "SELECT * FROM ins UNION ALL "
        "SELECT return_id, order_id, status FROM returns WHERE order_id = %(oid)s AND NOT EXISTS (SELECT 1 FROM ins)",
        {"oid": order_id, "r": reason, "e": evidence}, timeout_ms=2000)
    r = dict(zip(cols, rows[0]))
    return {"return_id": f"RET-{int(r['return_id']):04d}", "order_id": r["order_id"], "status": r["status"],
            "next_step": "Courier pickup within 2 working days. Refund 5–7 working days after pickup."}


ORDER_ID = {"type": "string", "pattern": "^NK-[0-9]{5}$",
            "description": "Nila Kart order number, exactly like NK-10234"}

GET_ORDER = Tool(
    name="get_order",
    description=("Look up ONE Nila Kart order by its order number. Returns status (placed, packed, shipped, "
                 "delivered, cancelled), items, amount in rupees, dates, and whether the 7-day return window is open. "
                 "Use it whenever the customer asks about a specific order. Does not return personal details."),
    input_schema={"type": "object", "properties": {"order_id": ORDER_ID},
                  "required": ["order_id"], "additionalProperties": False},
    fn=get_order, read_only=True, timeout=3.0)

START_RETURN = Tool(
    name="start_return",
    description=("Start a return for a DELIVERED order inside the 7-day window. This CHANGES data: only call it "
                 "after you have shown the customer the order and they have said yes. One return per order."),
    input_schema={"type": "object", "properties": {
        "order_id": ORDER_ID,
        "reason": {"type": "string", "enum": ["damaged", "wrong_item", "not_as_described", "changed_mind"]},
        "evidence": {"type": "string", "maxLength": 300,
                     "description": "One line on what the photo shows, e.g. 'tumbler dented on one side'"}},
        "required": ["order_id", "reason"], "additionalProperties": False},
    fn=start_return, read_only=False, timeout=3.0)
