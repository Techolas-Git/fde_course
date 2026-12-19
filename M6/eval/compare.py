"""Compare two evaluation runs (M6.12, used again in M6.18): did the change help, and did it break anything?

  python3 eval/compare.py eval/runs/hr-pipeline.json eval/runs/hr-agent.json

Prints every headline metric side by side, then the questions that FLIPPED. A change that improves the average
but breaks 3 questions that used to pass is a regression: look at those 3 before you keep the change.
Rule of the fix loop: change ONE thing, re-run the FULL set, compare, keep or undo.
"""
import json, sys

KEYS = [("correct_with_citation", "correct + cited", "{:.0%}", +1), ("refused_when_should", "refused when should", "{:.0%}", +1),
        ("wrong_refusals", "wrong refusals", "{}", -1), ("faithfulness", "faithfulness", "{:.2f}", +1),
        ("answer_relevancy", "answer relevancy", "{:.2f}", +1), ("context_recall", "context recall", "{:.2f}", +1),
        ("context_precision", "context precision", "{:.2f}", +1), ("p90_latency_s", "p90 latency (s)", "{:.2f}", -1),
        ("rs_per_question", "Rs per question", "{:.4f}", -1), ("passed", "questions passed", "{}", +1)]


def compare(a, b):
    sa, sb = a["summary"], b["summary"]
    if a["golden"] != b["golden"]:
        print(f"WARNING: different golden sets ({a['golden']} vs {b['golden']}): compare runs on the SAME set.\n")
    out = [f"{'metric':22} {a['system'] + ' (A)':>22} {b['system'] + ' (B)':>22}   change"]
    for k, name, f, good in KEYS:
        va, vb = sa[k], sb[k]
        if va is None or vb is None:
            out.append(f"{name:22} {str(va):>22} {str(vb):>22}   not comparable")
            continue
        d = vb - va
        mark = "same" if abs(d) < 1e-9 else ("better" if d * good > 0 else "WORSE")
        out.append(f"{name:22} {f.format(va):>22} {f.format(vb):>22}   {mark}")
    ra, rb = {r["id"]: r for r in a["rows"]}, {r["id"]: r for r in b["rows"]}
    fixed = [i for i in ra if not ra[i]["passed"] and rb[i]["passed"]]
    broke = [i for i in ra if ra[i]["passed"] and not rb[i]["passed"]]
    out.append(f"\nFixed by B ({len(fixed)}): " + (", ".join(f"{i} ({ra[i]['bucket']})" for i in fixed) or "none"))
    out.append(f"Broken by B ({len(broke)}): " + (", ".join(f"{i} (now {rb[i]['bucket']})" for i in broke) or "none"))
    for i in broke:
        out.append(f"  {i}: {rb[i]['q']}\n      B answered: {rb[i]['answer'][:100]}")
    verdict = "KEEP B" if len(fixed) > len(broke) and not broke else (
        "LOOK FIRST: B fixes some and breaks some" if fixed and broke else
        ("UNDO B: it only breaks things" if broke else "NO CHANGE in pass/fail"))
    out.append(f"\nVerdict: {verdict}")
    return "\n".join(out)


if __name__ == "__main__":
    a, b = (json.load(open(p)) for p in sys.argv[1:3])
    print(compare(a, b))
