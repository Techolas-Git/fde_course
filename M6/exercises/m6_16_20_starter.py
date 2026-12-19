"""Exercises M6.16-M6.20 (code parts). The writing parts are in each unit's Exercises sheet.

  python3 exercises/m6_16_20_starter.py PL1    # a group's cost, by hand and in code
  python3 exercises/m6_16_20_starter.py PL2    # which stops are closed on a day
  python3 exercises/m6_16_20_starter.py PL3    # an auto for a family of four
  python3 exercises/m6_16_20_starter.py R3     # the biggest failure bucket in a run, and what to try
  python3 exercises/m6_16_20_starter.py S1     # your own 5 searches: keyword, vector or hybrid?
Fill in every TODO. Answers are checked by the trainer (the solutions are not in this zip).
"""
import json, os, sys
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
os.chdir(ROOT)
sys.path[:0] = [ROOT, os.path.join(ROOT, "eval"), os.path.join(ROOT, "city_guide")]
from plan_maths import party_cost, closed_on, auto_fare, leg
from ragkit.chunking import load_corpus, sections

SEC = {(d["doc"], s["section_no"]): s for d in load_corpus("data/travel_kochi") for s in sections(d)}


# ---------- M6.16 ----------
def PL1_group_cost():
    """2 adults and children aged 4, 9 and 13: the Indo-Portuguese Museum (sights_fort_kochi.md s5) and Kathakali
    (culture.md s1). First work it out BY HAND from the text (write it in the comment), then with party_cost().
    Do they agree? If not, which one is right, and why? (Hint: who counts as a child at each place?)"""
    museum, kathakali = SEC[("sights_fort_kochi.md", 5)]["text"], SEC[("culture.md", 1)]["text"]
    # BY HAND: museum = TODO, Kathakali = TODO
    # TODO: print party_cost(...) for both, and one sentence on any difference
    print("TODO")


def PL2_closed(day="friday"):
    """Return the names of every section in the corpus that is closed (all day or in the morning) on `day`."""
    # TODO: loop over SEC, use closed_on(text)
    return []


def PL3_auto_for_four():
    """A family of four goes from Fort Kochi to Mattancherry. How many autos, and what is the total fare?
    Use leg() with the distance table (transport_road.md s4) and the Water Metro text (transport_water.md s1)."""
    # TODO
    print("TODO")


# ---------- M6.18 ----------
def R3_top_bucket(run_path="eval/runs/city-my_guide.json"):
    """Read a saved run (python3 city_guide/scoreboard.py --guide my_guide makes it). Return the biggest failure
    bucket, its count, two example question ids, and the ONE change you will try first (eval/buckets.py has hints)."""
    run = json.load(open(run_path))
    # TODO
    return {"bucket": "TODO", "count": 0, "examples": [], "try_first": "TODO"}


# ---------- M6.19 ----------
MY_SEARCHES = [  # TODO: 5 searches YOU would type, with the section that answers each (doc, section number)
    # {"type": "exact", "q": "...", "doc": "food.md", "section": 2},
]


def S1_my_searches():
    from common import corpus, embedder
    from ragkit.chunking import chunk_corpus
    from ragkit.retriever import Retriever
    from ragkit.metrics import first_rank
    r = Retriever(chunk_corpus(corpus(), "structure"), embedder())
    for q in MY_SEARCHES:
        ranks = [first_rank(r.search(q["q"], mode=m, k=3), q) for m in ["keyword", "vector", "hybrid"]]
        print(f"{q['type']:8} {q['q'][:50]:50} keyword {ranks[0]}  vector {ranks[1]}  hybrid {ranks[2]}")
    # TODO: one sentence: which search would you ship, and why, from YOUR five?


if __name__ == "__main__":
    ex = sys.argv[1] if len(sys.argv) > 1 else "PL1"
    out = {"PL1": PL1_group_cost, "PL2": PL2_closed, "PL3": PL3_auto_for_four, "R3": R3_top_bucket,
           "S1": S1_my_searches}[ex]()
    if out is not None:
        print(out)
