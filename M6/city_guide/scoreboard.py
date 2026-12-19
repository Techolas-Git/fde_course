"""The scoreboard (M6.14): run your guide on the golden dataset and see where you stand against the thresholds
you agreed with the founder. Run it at the end of every sprint, and after every change.

  python3 city_guide/scoreboard.py --guide my_guide                  # your guide (city_guide/my_guide.py)
  python3 city_guide/scoreboard.py --guide my_guide --failures       # every failure, with its bucket
  python3 city_guide/scoreboard.py --guide my_guide --golden golden_kochi_draft.json

Each run is saved to eval/runs/city-<guide>.json (other golden sets get their name added); compare two runs with eval/compare.py.
"""
import argparse, importlib, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "eval"))
from common import load
from judge import CourseJudge
from runner import evaluate, save, print_summary, print_failures

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--guide", default="my_guide", help="module in city_guide/ that defines GUIDE")
    ap.add_argument("--golden", default="golden_kochi_v1.json")
    ap.add_argument("--thresholds", default="thresholds_kochi.json")
    ap.add_argument("--failures", action="store_true")
    a = ap.parse_args()
    guide = importlib.import_module(a.guide).GUIDE()
    run = evaluate(guide, load(a.golden), load(a.thresholds), CourseJudge(guide.emb))
    save(run, os.path.join(HERE, "..", "eval", "runs", f"city-{a.guide}" + ("" if a.golden == "golden_kochi_v1.json" else "-" + a.golden.replace(".json", "")) + ".json"))
    print_summary(run)
    if a.failures:
        print_failures(run, limit=20)
