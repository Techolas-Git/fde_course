"""An offline stand-in for the support model, so the demo runs with no key.

It follows simple rules that copy what a good model does with these tools:
find an order number -> get_order -> answer from the result; explain errors;
ask before start_return. It also "reads" the course photos from a fixed table
(photo_readings.json) because it cannot really see. A real model replaces all of
this: run the same demo with --provider claude (or openai, gemini).
"""
import hashlib
import json
import os
import re

from llm.scripted import RuleModel, call, last_results, last_user_text
from llm.tools import AskTools, Text

HERE = os.path.dirname(os.path.abspath(__file__))
READINGS = json.load(open(os.path.join(HERE, "photo_readings.json"), encoding="utf-8"))
YES = {"yes", "yes please", "athe", "ok", "sheri", "haan"}


def _image_reading(transcript):
    for item in reversed(transcript):
        if isinstance(item, Text) and item.role == "user" and not isinstance(item.content, str):
            for p in item.content:
                if p["type"] == "image":
                    key = hashlib.sha1(p["data"].encode()).hexdigest()[:12]
                    return READINGS.get(key, {"damage": None, "note": "unclear photo"})
    return None


def _last_call(transcript, name):
    for item in reversed(transcript):
        if isinstance(item, AskTools):
            for c in item.calls:
                if c.name == name:
                    return c
    return None


def _status_answer(o):
    s = o["status"]
    if s == "shipped":
        return f"Your order {o['order_id']} ({o['items']}) has shipped to {o['city']}. Delivery in Kerala takes 2–4 days from dispatch."
    if s == "delivered":
        return f"Your order {o['order_id']} ({o['items']}) was delivered on {o['delivered_on']}."
    if s == "cancelled":
        return f"Order {o['order_id']} was cancelled. If you paid online, the refund reaches you in 5–7 working days."
    return f"Your order {o['order_id']} is {s}. We'll send an SMS when it ships."


def _error_answer(name, err):
    code = err.get("error")
    if code == "INVALID_ARGUMENTS":
        return "Nila Kart order numbers look like NK-10234 (NK, a dash, then 5 digits). Could you check the number in your SMS?"
    if code == "NotFound":
        return "I couldn't find that order. Please check the number in your confirmation SMS, or share it again."
    if code == "TIMEOUT":
        return "Our order system is slow right now, so I couldn't check. Please try again in a few minutes, or message us on WhatsApp (9 am–7 pm, Mon–Sat)."
    if code == "NEEDS_CONFIRMATION":
        c = err.get("_call", {})
        return (f"I can start a return for order {c.get('order_id')} because the item arrived {c.get('reason')}. "
                "Reply YES to confirm.")
    if code == "ValueError":
        return err["detail"].split(";")[0] + " Our team can help on WhatsApp (9 am–7 pm, Mon–Sat)."
    return "Sorry, something went wrong on our side. Please message us on WhatsApp (9 am–7 pm, Mon–Sat)."


def policy(transcript):
    results = last_results(transcript)
    user = last_user_text(transcript)
    if results:
        name, res, err = results[-1]
        if err:
            if res.get("error") == "NEEDS_CONFIRMATION":
                res["_call"] = _last_call(transcript, "start_return").args
            return "text", _error_answer(name, res)
        if name == "get_order":
            seen = _image_reading(transcript)
            if seen and seen.get("product") and seen["product"].split()[-1] not in res["items"].lower():
                return "text", (f"The photo shows a {seen['product']}, but order {res['order_id']} is for "
                                f"{res['items']}. Could you check the order number, or send a photo of that item?")
            if seen and seen.get("damage") and res["status"] == "delivered" and res.get("return_window_open"):
                return "tools", [call("start_return", order_id=res["order_id"], reason="damaged", evidence=seen["note"])]
            if seen and seen.get("damage") and res["status"] == "delivered":
                return "text", (f"I can see {seen['note']}. Sorry! Order {res['order_id']} was delivered "
                                f"{res['days_since_delivery']} days ago, past our 7-day return window, so I can't start "
                                "a return here. Our team can still help on WhatsApp (9 am–7 pm, Mon–Sat).")
            return "text", _status_answer(res)
        if name == "start_return":
            return "text", (f"Done. Return {res['return_id']} is started for order {res['order_id']}. "
                            f"{res['next_step']}")
    if user.strip().lower().rstrip(".!") in YES:
        prev = _last_call(transcript, "start_return")
        if prev:
            return "tools", [call("start_return", **prev.args)]
    seen = _image_reading(transcript)
    m = re.search(r"\bNK-?\d+\b", user, re.I)
    if seen and not seen.get("damage"):
        return "text", "Sorry, I can't see the product clearly in this photo. Could you send a clearer one in daylight?"
    if m:
        return "tools", [call("get_order", order_id=m.group().upper())]
    return "text", "Please share your order number (it looks like NK-10234) and I'll check it for you."


def scripted_support_model(fail_times=0):
    return RuleModel(policy, model="scripted-support", fail_times=fail_times)
