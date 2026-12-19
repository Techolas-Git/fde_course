"""Run the evaluation (M6.12).

  python3 eval/run_eval.py hr-pipeline            # the M6.09 HR assistant on the HR golden set
  python3 eval/run_eval.py hr-agent               # the M6.10 version (multi-step)
  python3 eval/run_eval.py hr-pipeline --failures # also print each failure with a fix to try
  python3 eval/run_eval.py hr-pipeline --min-overlap 0.5 --save eval/runs/hr-pipeline-strict.json

Runs are saved to eval/runs/<system>.json; compare two with eval/compare.py.
"""
import argparse, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
os.chdir(os.path.join(HERE, ".."))
from systems import SYSTEMS
from judge import CourseJudge
from runner import evaluate, save, print_summary, print_failures

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("system", choices=list(SYSTEMS))
    ap.add_argument("--golden", default="data/hr_eval/golden_hr_v1.json")
    ap.add_argument("--thresholds", default="data/hr_eval/thresholds_hr.json")
    ap.add_argument("--min-overlap", type=float, default=0.34, help="weak-evidence threshold (refuse below it)")
    ap.add_argument("--max-sentences", type=int, default=1)
    ap.add_argument("--save")
    ap.add_argument("--failures", action="store_true")
    a = ap.parse_args()
    system = SYSTEMS[a.system](max_sentences=a.max_sentences, min_overlap=a.min_overlap)
    run = evaluate(system, json.load(open(a.golden)), json.load(open(a.thresholds)), CourseJudge(system.emb))
    save(run, a.save or f"eval/runs/{a.system}.json")
    print_summary(run)
    if a.failures:
        print_failures(run)
