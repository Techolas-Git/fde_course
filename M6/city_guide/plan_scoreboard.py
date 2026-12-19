"""The plan scoreboard (M6.16, M6.18): run your planner on the golden plan requests and check every plan in code.

  python3 city_guide/plan_scoreboard.py --planner my_planner             # your planner (city_guide/my_planner.py)
  python3 city_guide/plan_scoreboard.py --planner my_planner --failures  # what failed, and why
  python3 city_guide/plan_scoreboard.py --planner my_planner --show P04  # print one plan

Runs are saved to eval/runs/plans-<planner>[-<mode>].json.
"""
import argparse, importlib, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "eval"))
from common import load, CORPUS
from plan_check import run, print_board, print_fails, section_index

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--planner", default="my_planner")
    ap.add_argument("--mode", default=None, help="fixed or agent, if your planner has modes")
    ap.add_argument("--golden", default="golden_plans_v1.json")
    ap.add_argument("--failures", action="store_true")
    ap.add_argument("--show", default=None)
    a = ap.parse_args()
    mod = importlib.import_module(a.planner)
    planner = mod.PLANNER(mode=a.mode) if a.mode else mod.PLANNER()
    rows = run(planner, load(a.golden), section_index(CORPUS))
    tag = a.planner + (f"-{a.mode}" if a.mode else "")
    os.makedirs(os.path.join(HERE, "..", "eval", "runs"), exist_ok=True)
    json.dump(rows, open(os.path.join(HERE, "..", "eval", "runs", f"plans-{tag}.json"), "w"), indent=1, ensure_ascii=False)
    print_board(rows, getattr(planner, "name", a.planner) + (f" [{a.mode}]" if a.mode else ""))
    if a.failures:
        print_fails(rows)
    if a.show:
        print("\n" + next(r["text"] for r in rows if r["id"] == a.show))
