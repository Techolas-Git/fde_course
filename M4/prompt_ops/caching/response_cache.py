"""Response caching: answer repeated FAQ questions from memory, without calling the model.

    python3 prompt_ops/caching/response_cache.py

Different from PROMPT caching (the provider reuses work on your prompt's start).
Here WE store whole answers. It's free and instant, but only safe for answers that
are the same for everyone and don't change often.

NEVER cache:
  - anything personal (order status, addresses, phone numbers, a patient's appointment)
  - anything that changes (stock, today's availability, prices during a sale)
  - answers produced from a tool call
"""
import re
import time

FAQ_TTL = 24 * 3600          # FAQ answers can live a day; clear the cache when the policy changes
PERSONAL = re.compile(r"\b(NK-\d{5}|\d{10}|my order|ente order|address|phone|booking|appointment|account)\b", re.I)
CHANGING = re.compile(r"\b(stock|available|today|now|innu|sale|offer|price|discount)\b", re.I)


def normalise(q):
    """Same question, different spelling -> same key."""
    q = q.lower().strip()
    q = re.sub(r"[^\w\s]", "", q)
    q = re.sub(r"\s+", " ", q)
    return q


class ResponseCache:
    def __init__(self, ttl=FAQ_TTL, clock=time.time):
        self.ttl, self.clock, self.store = ttl, clock, {}
        self.hits = self.misses = self.skipped = 0

    def cacheable(self, question, used_tool=False):
        return not used_tool and not PERSONAL.search(question) and not CHANGING.search(question)

    def get(self, question):
        item = self.store.get(normalise(question))
        if item and item[1] > self.clock():
            self.hits += 1
            return item[0]
        self.misses += 1
        return None

    def put(self, question, answer, used_tool=False):
        if not self.cacheable(question, used_tool):
            self.skipped += 1
            return False
        self.store[normalise(question)] = (answer, self.clock() + self.ttl)
        return True


def answer(cache, question, model_call):
    hit = cache.get(question)
    if hit is not None:
        return hit, "cache"
    text, used_tool = model_call(question)
    cache.put(question, text, used_tool)
    return text, "model"


if __name__ == "__main__":
    def fake_model(q):          # stands in for the real assistant
        if "nk-" in q.lower():
            return "Order NK-48213 is out for delivery today.", True     # came from lookup_order
        if "dubai" in q.lower():
            return "Sorry, we deliver within India only.", False
        if "free" in q.lower():
            return "Delivery is free for orders of Rs 999 or more.", False
        return "Please ask human support on WhatsApp.", False

    c = ResponseCache()
    qs = ["Do you ship to Dubai?", "do you ship to dubai", "Is delivery free?", "Do you ship to DUBAI??",
          "Where is my order NK-48213?", "Where is my order NK-48213?", "Is delivery free?"]
    for q in qs:
        text, src = answer(c, q, fake_model)
        print(f"{src:6} | {q:30} | {text}")
    print(f"\nhits {c.hits}, model calls {c.misses}, refused to cache {c.skipped} (personal or from a tool)")
