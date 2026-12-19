"""Context engineering: WHAT goes into the context window, in WHAT ORDER, within a BUDGET.

Order (most stable first, newest last):
  1. instructions (the system prompt template)      fixed
  2. policies / facts                                fixed
  3. this customer's data (only what's needed)       per customer
  4. summary of older turns                          per conversation
  5. recent history                                  trimmed to fit
  6. the latest message                              always kept, always last
"""
from dataclasses import dataclass, field
from typing import List

from llm import Message
from llm.fake import rough_tokens

# Only these customer fields may go into a prompt. Phone, email and address stay out:
# the model doesn't need them to answer, and every extra copy is a privacy risk.
ALLOWED_CUSTOMER_FIELDS = ("first_name", "city", "order_id", "order_status", "items", "order_total_inr")


def minimal_customer(record: dict) -> dict:
    return {k: record[k] for k in ALLOWED_CUSTOMER_FIELDS if k in record}


@dataclass
class Context:
    system: str
    messages: List[Message]
    report: list = field(default_factory=list)   # (part, tokens, note) rows for printing

    @property
    def tokens(self):
        return sum(t for _, t, _ in self.report)


def build_context(instructions, customer, summary, history, latest, budget=1200, count=rough_tokens):
    """Return a Context that fits in `budget` tokens (rough count), dropping the OLDEST history first."""
    cust = minimal_customer(customer or {})
    parts = [("instructions + facts", instructions)]
    if cust:
        parts.append(("customer data", "<customer>\n" + "\n".join(f"{k}: {v}" for k, v in cust.items()) + "\n</customer>"))
    if summary:
        parts.append(("summary of older turns", f"<earlier_in_this_chat>\n{summary}\n</earlier_in_this_chat>"))
    system = "\n\n".join(text for _, text in parts)
    report = [(name, count(text), "") for name, text in parts]
    fixed = sum(t for _, t, _ in report) + count(latest)
    room = budget - fixed
    kept, used = [], 0
    for m in reversed(history):                    # newest first
        t = count(m.content)
        if used + t > room:
            break
        kept.append(m)
        used += t
    kept.reverse()
    while kept and kept[0].role != "user":         # a chat must start with the user
        used -= count(kept[0].content)
        kept.pop(0)
    dropped = len(history) - len(kept)
    report.append(("recent history", used, f"{len(kept)} kept, {dropped} dropped"))
    report.append(("latest message", count(latest), "always kept"))
    return Context(system, kept + [Message("user", latest)], report)
