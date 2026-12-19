"""Write the evaluation report (M6.12) from a saved run: the 1-2 page document the client reads.

  python3 eval/report.py eval/runs/hr-agent.json --out hr_demo/EVAL_REPORT.md

Sections (the same as the EVAL_REPORT.md template): what we tested and how; the golden dataset; results against
the thresholds; what fails, with real examples; what we changed; known limits; cost. The numbers are filled in from
the run; the sentences in [square brackets] are for YOU to write - a report is an argument, not a printout.
"""
import argparse, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from buckets import FIX_HINT

NAMES = {"correct_with_citation": "Correct answer with a correct citation", "refused_when_should":
         "Refused when it should (unanswerable / not allowed)", "faithfulness": "Faithfulness (claims supported by their source)",
         "p90_latency_s": "Answer time, 9 in 10 questions (p90)", "rs_per_question": "Cost per question"}


def fmt(k, v):
    return {"p90_latency_s": f"{v:.1f} s", "rs_per_question": f"Rs {v:.3f}", "faithfulness": f"{v:.2f}"}.get(k, f"{v:.0%}")


def target(k, v):
    return {"p90_latency_s": f"<= {v:.1f} s", "rs_per_question": f"<= Rs {v}", "faithfulness": f">= {v:.2f}",
            "refused_when_should": f"{v:.0%}"}.get(k, f">= {v:.0%}")


def report(run, title, meta, baseline=None):
    s, th = run["summary"], run["thresholds"]
    L = [f"# Evaluation report: {title}", "",
         f"System version: {run['system']} · Golden dataset: {run['golden']}, {run['size']} questions, "
         f"signed off by {meta.get('signed_off_by', '[expert]')} · Judge: {run['judge']}", "",
         "## 1. What we tested and how",
         ("Every question in the golden dataset was asked as the user it belongs to (permissions on). " if any(r.get("user") for r in run["rows"]) else "Every question in the golden dataset was asked once, as a traveller would ask it. ") + f"Each answer was "
         f"scored for correctness against the expert's answer, citation, faithfulness to its source, refusals, answer "
         f"time and cost. Pass = correct, correctly cited and within the time budget; for unanswerable or not-allowed "
         f"questions, pass = an honest refusal.", "",
         "## 2. Results against the agreed thresholds",
         f"Success metric agreed with the client: {th.get('success_metric', '[from the discovery call]')}", "",
         "| Measure | Target | Result | Pass? |", "|---|---|---|---|"]
    for k in ["correct_with_citation", "refused_when_should", "faithfulness", "p90_latency_s", "rs_per_question"]:
        L.append(f"| {NAMES[k]} | {target(k, th[k])} | {fmt(k, s[k])} | {'Yes' if s['checks'][k] else '**No**'} |")
    L += ["", f"Questions passed: {s['passed']} of {run['size']} (by type: " +
          ", ".join(f"{k} {v}" for k, v in s["by_type"].items()) + ").",
          f"Also measured: answer relevancy {s['answer_relevancy']:.2f}, context recall {s['context_recall']:.2f}, "
          f"context precision {s['context_precision']:.2f}, median answer time {s['median_latency_s']:.1f} s (modelled; "
          f"[replace with the measured time from the live app]).", "",
          "[Two plain sentences for the client: is it good enough to use, and for what?]", "",
          "## 3. What still fails (failure buckets)", "", "| Bucket | Count | What we will try |", "|---|---|---|"]
    for b, n in s["buckets"].items():
        L.append(f"| {b.replace('_', ' ')} | {n} | {FIX_HINT[b]} |")
    L += ["", "Examples:"]
    for r in [r for r in run["rows"] if not r["passed"]][:4]:
        L.append(f"- {r['id']} ({r['bucket'].replace('_', ' ')}): \"{r['q']}\" → \"{r['answer'][:90]}"
                 f"{'...' if len(r['answer']) > 90 else ''}\"")
    L += ["", "## 4. What we changed"]
    if baseline:
        b = baseline["summary"]
        L.append(f"Compared with the previous version ({baseline['system']}): correct + cited "
                 f"{b['correct_with_citation']:.0%} → {s['correct_with_citation']:.0%}; p90 answer time "
                 f"{b['p90_latency_s']:.1f} s → {s['p90_latency_s']:.1f} s; cost Rs {b['rs_per_question']:.3f} → "
                 f"Rs {s['rs_per_question']:.3f} per question. [Why the change was worth it, or not.]")
    else:
        L.append("[One line per change: what, why, and the before/after number from compare.py.]")
    L += ["", "## 5. Known limits", "[Questions it gets wrong and why; what users should not rely on it for.]", "",
          "## 6. Cost",
          f"Answering: about Rs {s['rs_per_question']:.3f} per question (Rs {s['rs_per_question'] * 1000:.0f} per 1,000 "
          f"questions). Running this evaluation with an LLM judge: about Rs {s['judge_rs_per_question'] * run['size']:.0f} "
          f"per full run of {run['size']} questions.", ""]
    return "\n".join(L)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("run")
    ap.add_argument("--baseline")
    ap.add_argument("--golden", default="data/hr_eval/golden_hr_v1.json")
    ap.add_argument("--title", default="HR policy assistant")
    ap.add_argument("--out")
    a = ap.parse_args()
    run = json.load(open(a.run))
    base = json.load(open(a.baseline)) if a.baseline else None
    text = report(run, a.title, json.load(open(a.golden))["meta"], base)
    if a.out:
        open(a.out, "w").write(text)
        print(f"wrote {a.out} ({len(text.split())} words)")
    else:
        print(text)
