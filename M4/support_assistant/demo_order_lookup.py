"""M4.11 demo step: the Nila Kart assistant gets its order-lookup tool.

    python3 support_assistant/demo_order_lookup.py                    # offline stand-in model
    python3 support_assistant/demo_order_lookup.py --provider claude  # real model (key needed)

Five customer messages show the loop working AND failing safely:
  1. a good order number          -> get_order -> answer
  2. a wrong-format number        -> INVALID_ARGUMENTS goes back -> model asks again
  3. a number that doesn't exist  -> NotFound goes back -> model explains
  4. no number at all             -> model asks for it, no tool call
  5. the database is slow         -> TIMEOUT goes back -> polite message
"""
import argparse
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from llm.tool_loop import run_tool_loop
from llm.tools import Tool
from support_assistant.order_tools import GET_ORDER, get_order
from support_assistant.policy import STORE_POLICY_TOOLS
from support_assistant.scripted_brain import scripted_support_model


def slow_get_order(order_id):
    time.sleep(4)                         # pretend the database is overloaded
    return get_order(order_id)


SLOW = Tool(GET_ORDER.name, GET_ORDER.description, GET_ORDER.input_schema, slow_get_order, True, timeout=1.0)

CASES = [
    ("Where is my order NK-10234?", GET_ORDER),
    ("Order NK-1023 status please", GET_ORDER),
    ("Has NK-99999 shipped?", GET_ORDER),
    ("My parcel hasn't come yet", GET_ORDER),
    ("Where is NK-10245?", SLOW),
]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--provider", default="scripted")
    a = ap.parse_args()
    if a.provider == "scripted":
        model = scripted_support_model()
    else:
        from llm.tool_providers import get_tool_model
        model = get_tool_model(a.provider)
    for q, tool in CASES:
        print(f"\nCUSTOMER: {q}")
        r = run_tool_loop(model, q, [tool], system=STORE_POLICY_TOOLS, max_steps=4, log=lambda s: print("  " + s))
        print(f"ASSISTANT: {r.answer}")


if __name__ == "__main__":
    main()
