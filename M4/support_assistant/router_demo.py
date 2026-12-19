"""M4.13 demo step: the support assistant's router.

    intent   -> local open model first (cheap, private); cascade to hosted if unsure
    personal data in the message -> intent stays local, and the phone/email is masked before any hosted call
    order_status / return -> the tool loop (hosted model) from M4.11–M4.12
    hosted model down -> fallback to a second provider

    python3 support_assistant/router_demo.py           # stand-ins
"""
import json
import random
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from llm.router import PERSONAL, cascade, has_personal_data
from llm.tool_loop import run_tool_loop
from routing.router_lab import BigHosted, SmallLocal
from support_assistant.order_tools import GET_ORDER
from support_assistant.policy import STORE_POLICY_TOOLS
from support_assistant.scripted_brain import scripted_support_model

ITEMS = [json.loads(l) for l in open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                                                    "routing", "messages.jsonl"), encoding="utf-8")]


def mask(text):
    for p in PERSONAL:
        text = re.sub(p, "[hidden]", text)
    return text


def handle(text, small, big, answerer, fallback_answerer):
    if has_personal_data(text):
        label, conf, *_ = small.classify(text)
        route = f"intent {label} (local only: personal data)"
        text = mask(text)
    else:
        r = cascade(text, small, big)
        label, route = r.label, f"intent {r.label} by {r.model}{' [' + r.note + ']' if r.note else ''}"
    print(f"  router: {route}")
    if label not in ("order_status", "return"):
        return "(FAQ answer from the M4.06 prompt template; no tools needed)"
    for name, m in (("hosted", answerer), ("backup", fallback_answerer)):
        try:
            # in a router, retry briefly (2 tries), then fall back: the customer is waiting
            return run_tool_loop(m, text, [GET_ORDER], system=STORE_POLICY_TOOLS, max_steps=4,
                                 log=lambda s: print("    " + s),
                                 retry_kw={"tries": 2, "base": 0.5, "rng": random.Random(16)}).answer
        except Exception as e:
            print(f"  {name} answer model failed ({type(e).__name__}) -> trying backup")
    return "Sorry, we're having trouble. Please message us on WhatsApp (9 am–7 pm, Mon–Sat)."


def main():
    small, big = SmallLocal(), BigHosted(ITEMS)
    down = scripted_support_model(fail_times=99)         # a hosted model that is down
    for text, ans, label in [("Where is my order NK-10234?", scripted_support_model(), "normal"),
                             ("Kasavu saree stock undo?", scripted_support_model(), "normal"),
                             ("My number is 9847012345, call me about my order", scripted_support_model(), "personal data"),
                             ("Where is my order NK-10234?", down, "hosted model down")]:
        print(f"\nCUSTOMER ({label}): {text}")
        print("ASSISTANT:", handle(text, small, big, ans, scripted_support_model()))


if __name__ == "__main__":
    main()
