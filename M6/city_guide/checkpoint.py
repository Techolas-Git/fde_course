"""Checkpoint demo (end of M6.16): 5 minutes per team, three things the founder wants to see.

  python3 city_guide/checkpoint.py --guide my_guide --planner my_planner

  1. a normal question, answered with a source           ("Is the ferry running at 4 pm?")
  2. a Manglish follow-up                                ("Kids-nu ticket ethra?" after a question about Kathakali)
  3. the change working: one plan request from the golden plan set, checked in code
Then the trainer checks the design doc's change log: python3 city_guide/doc_check.py changelog <your design doc>
"""
import argparse, importlib, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "eval"))
from common import load, CORPUS
from plan_check import check_plan, section_index

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--guide", default="my_guide")
    ap.add_argument("--planner", default="my_planner")
    ap.add_argument("--plan", default="P04", help="which golden plan request to show")
    a = ap.parse_args()
    guide = importlib.import_module(a.guide).GUIDE()
    marks = []
    for label, q in [("1. Normal question", "Is the ferry running at 4 pm?"),
                     ("2. Manglish follow-up", "Kathakali kids-nu ticket ethra?")]:
        rec = guide.answer({"q": q})
        cited = bool(re.search(r"\[\d+\]", rec["answer"])) and not rec["refused"]
        marks.append(cited)
        print(f"{label}: {q}\n{rec['answer']}\n   -> {'answered with a source' if cited else 'NOT answered with a source'}\n")
    planner = importlib.import_module(a.planner).PLANNER()
    item = next(i for i in load("golden_plans_v1.json")["items"] if i["id"] == a.plan)
    rec = planner.plan(item["q"])
    ok, res = check_plan(item, rec, section_index(CORPUS))
    marks.append(ok)
    print(f"3. The change: {item['q']}\n{rec.get('text', '')}")
    for k, (good, why) in res.items():
        print(f"   [{'x' if good else ' '}] {k} {why}")
    print(f"\nCheckpoint: {sum(marks)}/3 shown working. Now show the design doc's change log.")
