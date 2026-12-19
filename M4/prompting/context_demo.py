"""M4.06: context engineering. Build the context for one support message within a token budget.

    python3 prompting/context_demo.py
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from llm import Message
from support_assistant.context import build_context
from support_assistant.prompting import system_prompt

CUSTOMER = {  # a row from the shop's database: more than the model needs
    "first_name": "Anjali", "phone": "9847012345", "email": "anjali@example.com",
    "address": "12/345 Market Road, Ernakulam", "city": "Kochi",
    "order_id": "NK-1042", "order_status": "packed", "items": "Kasavu saree x1", "order_total_inr": 2450,
}
HISTORY = []
for i in range(1, 13):
    HISTORY += [Message("user", f"Question {i}: is the saree pure cotton and how do I wash it? " * 2),
                Message("assistant", f"Answer {i}: yes, it is cotton; hand-wash in cold water and dry it in shade. " * 2)]
SUMMARY = "Anjali asked about fabric and washing for her kasavu saree; all answered."

if __name__ == "__main__":
    ctx = build_context(system_prompt("v3"), CUSTOMER, SUMMARY, HISTORY, "Can I still return it if I washed it once?",
                        budget=1000)
    print(f"{'part':26} {'tokens':>6}  note")
    for name, t, note in ctx.report:
        print(f"{name:26} {t:>6}  {note}")
    print(f"{'TOTAL':26} {ctx.tokens:>6}  budget 1000")
    print("\nCustomer data sent:", [ln for ln in ctx.system.splitlines() if ": " in ln and ln.split(":")[0] in
                                    ("first_name", "city", "order_id", "order_status", "items", "order_total_inr")])
    print("Phone/email/address in context?", any(s in ctx.system for s in ("9847012345", "anjali@", "Market Road")))
    print("First message sent:", ctx.messages[0].content[:40], "...")
