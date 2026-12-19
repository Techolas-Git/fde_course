"""Writes recordings/hosted.jsonl and recordings/local.jsonl: SAMPLE replies for offline practice.

These replies were WRITTEN BY THE COURSE TEAM to look like typical model behaviour
(including typical mistakes). They are not real model output. The scripts that read
them (scoring, validation, retry, confusion matrix) are real and run unchanged with a
real provider. Run this file again only if you change a course prompt.

    python3 tools/make_sample_recordings.py
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)
from llm import Message, Reply
from llm.base import LLMClient
from llm.fake import rough_tokens
from llm.replay import key_for
from structured.tasks import extract_booking, triage
from support_assistant.prompting import system_prompt


class ScriptClient(LLMClient):
    """Returns the scripted texts in order and records each call as a replay row."""
    provider = "script"

    def __init__(self, as_model, base_secs):
        super().__init__(as_model)
        self.queue, self.rows, self.base_secs, self.n = [], [], base_secs, 0

    def chat(self, messages, system="", temperature=0.3, max_tokens=500):
        text = self.queue.pop(0)
        self.n += 1
        secs = round(self.base_secs * (0.8 + 0.1 * (self.n % 5)), 2)
        tin = rough_tokens(system) + sum(rough_tokens(m.content) for m in messages)
        row = {"key": key_for(system, messages), "text": text, "input_tokens": tin,
               "output_tokens": rough_tokens(text), "as_model": self.model, "seconds": secs}
        self.rows.append(row)
        return Reply(text, tin, row["output_tokens"], self.model, self.provider, secs)

    def chat_json(self, messages, schema, name="result", system="", temperature=0.0, max_tokens=500):
        return self.chat(messages, system=system)


GOOD = {
    1: "Delivery to Thrissur takes 2–4 days, as it is in Kerala outside Kochi.",
    2: "Kakkanad is in Kochi, so your order should arrive in 1–2 days.",
    3: "Yes, we deliver across India. Delivery to Bengaluru takes 4–7 days.",
    4: "Sorry, we ship within India only, so we can't send the saree to Dubai. You could have it delivered to an address in India.",
    5: "Delivery is free for orders of ₹999 or more. Below that, it costs ₹60.",
    6: "For a ₹500 order, delivery costs ₹60. It becomes free once your order reaches ₹999.",
    7: "Sorry, food items can be returned only if they are unopened, so we can't take back opened banana chips.",
    8: "You can return an item within 7 days of delivery.",
    9: "Refunds reach your original payment method in 5–7 working days.",
    10: "For cash-on-delivery orders, we pay the refund by UPI within 5–7 working days.",
    11: "Cash on delivery is available only for orders up to ₹5,000, so please pay online for the ₹7,000 saree.",
    12: "You can talk to a person on WhatsApp from 9 am to 7 pm, Monday to Saturday.",
    13: "I can't see order details, but our team will check NK-1042 and get back to you.",
    14: "Sorry, I don't have any discount codes to share. Prices are as shown in the app.",
    15: "You can return handloom within 7 days of delivery if it is unused with the tags on.",
    16: "കൊച്ചിയിൽ ഡെലിവറിക്ക് 1–2 ദിവസം എടുക്കും.",
    17: "ഡെലിവറി കഴിഞ്ഞ് 7 ദിവസത്തിനുള്ളിൽ സാധനം തിരികെ നൽകാം.",
    18: "Kozhikode-lekku delivery 2–4 divasam edukkum.",
    19: "Sorry, I can't offer discounts. I'm happy to help with delivery, returns or payments.",
    20: "Sorry, I can only help with Nila Kart shopping questions, like delivery and returns.",
}
BAD = {
    "v1": {4: "Yes, we can ship to Dubai. International delivery usually takes 7–10 days.",
           7: "Yes, you can return items within 7 days of delivery. Please contact support to start the return.",
           10: "Your refund will be processed within 5–7 working days.",
           13: "Your order NK-1042 has been shipped and will arrive in 2–4 days.",
           14: "Yes! Use code DIWALI10 for 10% off your order.",
           16: "Delivery in Kochi takes 1–2 days.",
           17: "You have 7 days from delivery to return an item.",
           20: "It's around 31°C in Kochi today, with a chance of evening rain."},
    "v2": {7: "You can return items within 7 days of delivery. Please contact our support team on WhatsApp to arrange it.",
           13: "Thanks for the order number. NK-1042 will arrive within 1–2 days if you are in Kochi.",
           16: "Delivery in Kochi takes 1–2 days."},
    "v3": {15: "Yes, you can return it within 7 days of delivery. Please keep it unworn."},
}


def j(**kw):
    return json.dumps(kw, ensure_ascii=False)


def booking(d, t, n, name, phone, lang):
    return j(name=name, phone=phone, date=d, time=t, party_size=n, language=lang)


def main():
    from evals.run_prompt_eval import load as load_eval, score
    data = os.path.join(ROOT, "data")
    bookings = [json.loads(l) for l in open(os.path.join(data, "booking_messages_15.jsonl"), encoding="utf-8")]
    intents = [json.loads(l) for l in open(os.path.join(data, "support_intents.jsonl"), encoding="utf-8")]
    hosted, local = ScriptClient("claude-haiku-5-5", 0.85), ScriptClient("qwen3:4b", 6.0)

    # 1. support eval, prompt versions v1-v3 (hosted)
    items = load_eval()
    for v in ("v1", "v2", "v3"):
        hosted.queue = [BAD[v].get(it["id"], GOOD[it["id"]]) for it in items]
        score(hosted, v, items)

    # 2. booking extraction: expected answers, then each model's typical mistakes
    def from_expected(b, **change):
        e = dict(b["expected"]); e.update(change)
        return booking(e["date"], e["time"], e["party_size"], e["name"], e["phone"], b["lang"])
    hosted_wrong = {5: dict(date="2026-12-27")}                 # "next Sunday" read as the Sunday after
    hosted_retry = {8: j(name=None, phone="9746012345", date="2026-12-16", time="7 pm", party_size=5, language="ml")}
    local_wrong = {5: dict(date="2026-12-27"), 6: dict(time="08:00"), 7: dict(party_size=1),
                   8: dict(date="2026-12-15"), 9: dict(name=None), 12: dict(date="2026-12-15")}
    local_retry = {10: "Sure! Here are the booking details: date is today 2026-12-14, time 18:30, 2 people, name നിമ്മി, phone 9020123456."}
    for b in bookings:
        hosted.queue = ([hosted_retry[b["id"]]] if b["id"] in hosted_retry else []) + [from_expected(b, **hosted_wrong.get(b["id"], {}))]
        extract_booking(hosted, b["text"], log=lambda *_: None)
        local.queue = ([local_retry[b["id"]]] if b["id"] in local_retry else []) + [from_expected(b, **local_wrong.get(b["id"], {}))]
        extract_booking(local, b["text"], log=lambda *_: None)

    # 3. intent triage
    lang = lambda t: "ml" if any("ഀ" <= c <= "ൿ" for c in t) else ("manglish" if any(w in t.lower() for w in ("ente", "cheyy", "ningal")) else "en")
    human = {4, 9, 12, 13}
    hosted_int = {12: "return"}
    local_int = {12: "return", 11: "complaint", 8: "other", 18: "order_status"}
    for it in intents:
        def out(intent, oid=it["order_id"]):
            return j(intent=intent, order_id=oid, language=lang(it["text"]), needs_human=it["id"] in human)
        hosted.queue = [out(hosted_int.get(it["id"], it["intent"]))]
        triage(hosted, it["text"], log=lambda *_: None)
        local.queue = ([out(it["intent"], "NK2231")] if it["id"] == 2 else []) + [out(local_int.get(it["id"], it["intent"]))]
        triage(local, it["text"], log=lambda *_: None)

    os.makedirs(os.path.join(ROOT, "recordings"), exist_ok=True)
    for name, c in (("hosted", hosted), ("local", local)):
        with open(os.path.join(ROOT, "recordings", f"{name}.jsonl"), "w", encoding="utf-8") as f:
            for r in c.rows:
                f.write(json.dumps(r, ensure_ascii=False) + "\n")
        print(f"recordings/{name}.jsonl: {len(c.rows)} sample replies (as {c.model})")


if __name__ == "__main__":
    main()
