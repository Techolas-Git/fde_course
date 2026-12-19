"""YOUR one-day planner (M6.16): the change you agreed with the founder in M6.15.

This starter runs, and it is wrong in the ways a first version usually is. Run the scoreboard, then fix it:

  python3 city_guide/plan_scoreboard.py --planner my_planner --failures

What it does now (one search per slot, the freshers' fixed pipeline):
  read the request (plan_request.py, checked) -> one search per slot -> take the TOP hit -> add up the prices

The TODOs, in the order that fixes the most plans (check the scoreboard after each one):
  1. Is the stop OPEN that day for the slot? plan_maths.open_for(text, day, start, end). (The Friday trap.)
  2. Cost for THIS group, in code: plan_maths.party_cost(text, adults, child_ages). Never guess a total.
  3. Fit the budget: skip stops that cost more than the money left; keep some money back for lunch.
  4. A stop needs opening hours or a price in its source (a festival or a tip is not a place to go);
     a lunch with no price is not a free lunch.
  5. Travel between areas: plan_maths.leg(...) adds the auto or Water Metro, with its source.
  6. Guardrails: bookings -> say what you can do; a budget too small for lunch -> say so, with the cheapest total;
     a missing day or budget -> ask.
  7. Language: Hindi in English letters gets the plan in Hindi in English letters (Subah, Dopahar ka khana, Shaam,
     Kul kharcha); Malayalam gets the English plan + a note that Malayalam replies come in release 2.
  8. Professionals: if no stop fits, search again (drop the area filter, look for free stops, try their other
     interest), with a step limit and a rupee budget: the M6.10 loop.
"""
import re
from common import corpus, embedder
from plan_maths import fmt_time
from plan_request import read_request
from ragkit.chunking import chunk_corpus
from ragkit.retriever import Retriever
from ragkit.rerank import CourseReranker
from ragkit.agent import est_tokens

SLOTS = [("morning", 600, 720, ["sights", "culture"]), ("lunch", 750, 840, ["food"]),
         ("evening", 1020, 1140, ["culture", "sights"])]
QUERY = {"morning": "museum palace history", "lunch": "Kerala meal lunch", "evening": "evening show sunset"}


class MyPlanner:
    name = "my planner (starter)"

    def __init__(self, **kw):
        self.emb = embedder()
        self.r = Retriever(chunk_corpus(corpus(), "structure"), self.emb)
        self.rr = CourseReranker(self.emb)

    def plan(self, q):
        rec = {"q": q, "refused": False, "reason": None, "language": "en", "stops": [], "legs": [], "total": 0,
               "searches": 0, "llm_calls": 2, "tokens_in": est_tokens(q) + 150, "tokens_out": 0}
        r = read_request(q)
        lines = [f"One-day plan for {r['day']}. Budget Rs {r['budget']}."]
        for i, (slot, start, end, cats) in enumerate(SLOTS, 1):
            hits = self.r.search(QUERY[slot], mode="hybrid", k=5, filters={"category": cats}, rerank=self.rr, pool=20)
            rec["searches"] += 1
            h = hits[0]                                          # TODO 1-4: check open, cost, budget, a real place
            m = re.search(r"Rs ([\d,]+)", h["text"])
            cost = int(m.group(1).replace(",", "")) if m else 0  # TODO 2: this is ONE person's first price
            rec["stops"].append({"slot": slot, "doc": h["doc"], "section_no": h["section_no"], "name": h["section"],
                                 "start": start, "end": end, "cost": cost, "area": h.get("area")})
            rec["total"] += cost
            lines.append(f"{slot.title()} ({fmt_time(start)}): {h['section']}, Rs {cost} [{i}]")
        lines.append(f"Total about Rs {rec['total']}.")
        rec["text"] = "\n".join(lines)
        rec["tokens_out"] = est_tokens(rec["text"])
        return rec


PLANNER = MyPlanner
