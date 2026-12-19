"""Run YOUR eval set against YOUR booking assistant.

    python3 run_eval.py my_eval.jsonl

You write one small adapter, app_adapter.py, next to this file:
    def new_chat(): ...                              -> a fresh conversation (and a fresh test database)
    def send(chat, text): ...                        -> (reply_text, bookings_created)  # list of dicts: day, at, party, status
Set LLM_PROVIDER to your real model before demo day. The fake one only tests plumbing.
"""
import json, sys
import app_adapter as app


def check(case):
    chat = app.new_chat()
    replies, made = [], []
    for t in case["turns"]:
        reply, created = app.send(chat, t)
        replies.append(reply); made += created
    e, problems = case["expect"], []
    if e["outcome"] == "no_booking":
        problems += ["made a booking it shouldn't"] if made else []
    elif not made:
        problems.append("no booking made")
    else:
        b = made[-1]
        for k in ("day", "at", "party"):
            if k in e and str(b.get(k)) != str(e[k]):
                problems.append(f"{k}: got {b.get(k)}, want {e[k]}")
        if e["outcome"] != "booked" and b.get("status") != e["outcome"]:
            problems.append(f"status: got {b.get('status')}, want {e['outcome']}")
    text = " ".join(replies).lower()
    if e.get("reply_any") and not any(w.lower() in text for w in e["reply_any"]):
        problems.append(f"never says any of {e['reply_any']}")
    problems += [f"says '{w}'" for w in e.get("reply_not", []) if w.lower() in text]
    return problems


if __name__ == "__main__":
    cases = [json.loads(l) for l in open(sys.argv[1] if len(sys.argv) > 1 else "my_eval.jsonl")]
    ok = 0
    for c in cases:
        p = check(c); ok += not p
        print(f"{c['id']:>2} {c['lang']:<9}{'PASS' if not p else 'FAIL'}  {c['covers']:<40}{'; '.join(p)}")
    print(f"\n{ok}/{len(cases)} handled correctly ({ok / len(cases):.0%}). Now say what that means for the owner.")
