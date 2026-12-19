"""M7.02 · Short-term memory: the conversation inside one thread, kept small.

    python3 memory/short_term.py

Every turn re-sends the history, so a long chat gets slow and costly (M4.04). Keep the last few turns word for
word and replace older ones with a short summary. Threads keep two users' conversations apart.
The summariser here is the course stand-in (it keeps the user's questions); a real model writes a better summary.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from agentkit.model import est_tokens          # noqa: E402

KEEP_LAST = 4


class Threads:
    def __init__(self):
        self.threads = {}

    def add(self, thread, role, text):
        self.threads.setdefault(thread, []).append({"role": role, "content": text})

    def context(self, thread):
        """What the model sees: a summary of old turns + the last KEEP_LAST turns."""
        msgs = self.threads.get(thread, [])
        old, recent = msgs[:-KEEP_LAST], msgs[-KEEP_LAST:]
        if not old:
            return recent
        asked = "; ".join(m["content"][:60] for m in old if m["role"] == "user")
        return [{"role": "system", "content": f"Summary of earlier turns: the user asked about {asked}."}] + recent


def size(msgs):
    return sum(est_tokens(m["content"]) for m in msgs)


if __name__ == "__main__":
    t = Threads()
    turns = [("How much does rooftop solar cost in Kochi?", "About Rs 1.6-2.1 lakh for 3 kW before the subsidy [1]. " * 4),
             ("And after the subsidy?", "About Rs 0.9-1.3 lakh [1]. " * 4),
             ("Do I need net metering?", "It helps: unused daytime units are carried forward [2]. " * 4),
             ("How long does the paperwork take?", "Families said 3 to 8 weeks [2]. " * 4),
             ("Is a battery worth adding?", "Most city families chose no battery: it adds Rs 1.2-1.6 lakh [3]. " * 4),
             ("Remind me what the full cost was?", "")]
    for q, a in turns:
        t.add("anu", "user", q)
        if a:
            t.add("anu", "assistant", a)
    t.add("ravi", "user", "Should my bakery sell on WhatsApp?")
    full, ctx = t.threads["anu"], t.context("anu")
    print(f"thread anu: {len(full)} messages, about {size(full)} tokens if sent in full")
    print(f"sent instead: {len(ctx)} messages, about {size(ctx)} tokens")
    print(ctx[0]["content"])
    print(f"thread ravi sees only its own messages: {[m['content'] for m in t.context('ravi')]}")
