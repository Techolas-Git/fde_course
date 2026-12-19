"""The fix loop (M6.18): change ONE thing -> re-run the FULL golden set -> compare -> keep or undo.

  python3 city_guide/fix_loop.py --guide my_guide                          # the baseline run (saved)
  python3 city_guide/fix_loop.py --guide my_guide --set min_overlap=0.45   # one change, compared with the baseline
  python3 city_guide/fix_loop.py --guide my_guide --set pool=40 --keep     # good? make it the new baseline

Your guide's __init__ must accept the settings you change (see the reference: pool, k, min_overlap, rerank,
area_filter, second). Every run is saved in eval/runs/fix-<guide>-<change>.json; the log of what you tried, and
what you kept, goes in eval/runs/fix-<guide>-log.txt: copy it into your evaluation report.
"""
import argparse, importlib, json, os, shutil, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "eval"))
from common import load
from judge import CourseJudge
from runner import evaluate, save
from compare import compare

RUNS = os.path.join(HERE, "..", "eval", "runs")

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--guide", default="my_guide")
    ap.add_argument("--set", nargs="*", default=[], help="key=value settings for the guide")
    ap.add_argument("--keep", action="store_true", help="make this run the new baseline")
    ap.add_argument("--golden", default="golden_kochi_v1.json")
    a = ap.parse_args()
    opts = dict(kv.split("=", 1) for kv in a.set)
    guide = importlib.import_module(a.guide).GUIDE(**opts)
    tag = "-".join(f"{k}{v}" for k, v in opts.items()) or "baseline"
    run = evaluate(guide, load(a.golden), load("thresholds_kochi.json"), CourseJudge(guide.emb))
    run["system"] = tag
    os.makedirs(RUNS, exist_ok=True)
    path = os.path.join(RUNS, f"fix-{a.guide}-{tag}.json")
    save(run, path)
    base = os.path.join(RUNS, f"fix-{a.guide}-BASE.json")
    log = os.path.join(RUNS, f"fix-{a.guide}-log.txt")
    if not opts or not os.path.exists(base):
        shutil.copy(path, base)
        s = run["summary"]
        print(f"Baseline saved: {s['passed']}/{len(run['rows'])} passed, correct + cited {s['correct_with_citation']:.0%}")
        open(log, "a").write(f"baseline: {s['passed']} passed\n")
        sys.exit()
    report = compare(json.load(open(base)), run)
    print(report)
    verdict = report.strip().splitlines()[-1]
    if a.keep:
        shutil.copy(path, base)
        verdict += "  -> KEPT as the new baseline"
    open(log, "a").write(f"{tag}: {run['summary']['passed']} passed; {verdict}\n")
