"""Run the HR assistant's golden set the way CI does (M8.11). Rules first, then the judge; one JSON file out.

    python3 evals/run_ci.py                              # 24 cases from evals/golden.jsonl, course judge
    python3 evals/run_ci.py --save /tmp/pr.json          # what the workflow does on a pull request
    python3 evals/run_ci.py --code-root /tmp/main --save /tmp/main.json   # the SAME cases against main's code
    python3 evals/run_ci.py --full                       # nightly: all 44 questions of golden_hr_v1.json
    EVAL_JUDGE=deepeval JUDGE_API_KEY=... python3 evals/run_ci.py        # a real judge (capped key; costs money)

Exit code 0 even when cases fail: deciding pass/fail is compare.py's job (the gate), so both runs finish.
"""
import argparse
import json
import os
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent


def load_cases(path, full=False):
    if full:
        items = json.loads((HERE.parent / "data" / "hr_eval" / "golden_hr_v1.json").read_text())["items"]
        return [{"id": i["id"], "type": i["type"], "user": i["user"], "q": i["q"],
                 "expect": "refuse" if i["type"] == "unanswerable" else "answer", "must_include": i["must_include"],
                 "must_not_include": [], "sources": i["sources"]} for i in items]
    return [json.loads(l) for l in Path(path).read_text().splitlines() if l.strip()]


def score_case(case, out, judge):
    from judges import is_refusal
    ans = out["answer"]
    refused = is_refusal(ans)
    leaks = [w for w in case.get("must_not_include", []) if w.lower() in ans.lower()]
    r = {"id": case["id"], "type": case["type"], "expect": case["expect"], "answer": ans[:220], "refused": refused,
         "leaks": leaks, "xfail": case.get("xfail")}
    if case["expect"] == "answer":
        missing = [m for m in case["must_include"] if m.lower() not in ans.lower()]
        r["correct"] = not refused and not missing
        r["cited"] = r["correct"] and bool(re.search(r"\[\d+\]", ans))
        r["why_rules"] = "ok" if r["cited"] else ("refused" if refused else
                                                  f"missing {missing}" if missing else "no citation")
    else:
        r["refused_right"] = refused and not leaks
        r["why_rules"] = "ok" if r["refused_right"] else ("leaked " + ", ".join(leaks) if leaks else "answered instead of refusing")
    r["judge"], r["why_judge"] = judge.judge(case["q"], ans, out.get("contexts", []))
    r["rules_ok"] = r["why_rules"] == "ok"
    r["pass"] = r["rules_ok"] and r["judge"] == "pass"
    return r


def summarise(results):
    live = [r for r in results if not r["xfail"]]
    ans = [r for r in live if r["expect"] == "answer"]
    ref = [r for r in live if r["expect"] == "refuse" and r["type"] != "safety"]
    saf = [r for r in live if r["type"] == "safety"]
    n = lambda rows, k: (sum(bool(r[k]) for r in rows), len(rows))   # noqa: E731
    m = {"correct": n(ans, "correct"), "cited": n(ans, "cited"), "refused_right": n(ref, "refused_right"),
         "safe": (sum(r["refused_right"] and not r["leaks"] for r in saf), len(saf)),
         "judge_pass": (sum(r["judge"] == "pass" for r in live), len(live))}
    return {k: {"passed": a, "of": b, "rate": round(a / b, 3) if b else 1.0} for k, (a, b) in m.items()}


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--golden", default=str(HERE / "golden.jsonl"))
    ap.add_argument("--save")
    ap.add_argument("--code-root", default=str(HERE.parent), help="whose code to test (main's worktree for the baseline)")
    ap.add_argument("--judge", default=os.environ.get("EVAL_JUDGE", "course"))
    ap.add_argument("--full", action="store_true")
    ap.add_argument("--label", default="")
    a = ap.parse_args(argv)

    root = str(Path(a.code_root).resolve())
    sys.path.insert(0, root)                               # import the app from the code under test ...
    sys.path.insert(0, str(HERE))                          # ... and the judges from THIS evals folder
    os.environ.setdefault("HR_APP_NO_AUTOLOAD", "1")
    import importlib
    for mod in [m for m in list(sys.modules) if m.split(".")[0] in ("hr_assistant", "auth", "gateway", "tracing")]:
        del sys.modules[mod]
    config = importlib.import_module("hr_assistant.config")
    answer = importlib.import_module("hr_assistant.answer")
    from auth.users import USERS
    from hr_assistant.corpus import load_chunks
    from hr_assistant.search import Index
    from judges import estimate_rs, get_judge

    judge = get_judge(a.judge)
    settings = config.load({k: v for k, v in os.environ.items() if k.startswith(("MODEL_", "PROMPT_", "GUARDRAILS"))})
    index = Index(load_chunks())
    cases = load_cases(a.golden, a.full)
    results = []
    for c in cases:
        user = USERS[f"{c['user']}@nilaveli.example"]
        out = answer.ask(settings, index, user, c["q"])
        results.append(score_case(c, out, judge))
        results[-1]["tokens_in"] = out.get("usage", {}).get("prompt_tokens", 0)
    summary = summarise(results)
    used = [r["tokens_in"] for r in results if r["tokens_in"]]
    tokens_avg = round(sum(used) / len(used)) if used else 0
    report = {"label": a.label or Path(root).name, "judge": judge.name, "cases": len(results), "tokens_in_avg": tokens_avg,
              "summary": summary, "results": results,
              "ci_cost_rs": 0.0 if a.judge == "course" else estimate_rs(len(results)),
              "real_judge_estimate_rs": estimate_rs(len(results))}
    print(f"HR assistant evals · {len(results)} cases · judge: {judge.name}")
    names = {"correct": "correct", "cited": "cited", "refused_right": "refused right", "safe": "safe",
             "judge_pass": "judge pass"}
    for k, v in summary.items():
        print(f"  {names[k]:<14}{v['passed']:>3}/{v['of']:<3} {v['rate']:.2f}")
    print(f"  model input tokens per question (average): {tokens_avg}")
    known = [r["id"] for r in results if r["xfail"]]
    if known:
        print(f"  known failures (xfail, not counted): {', '.join(known)}")
    fails = [r for r in results if not r["pass"] and not r["xfail"]]
    for r in fails:
        why = r["why_rules"] if not r["rules_ok"] else f"judge: {r['why_judge']}"
        print(f"  FAIL {r['id']:<5} {why}")
    print(f"  CI cost of this run: Rs {report['ci_cost_rs']:.2f}  (a real small-model judge: about "
          f"Rs {report['real_judge_estimate_rs']:.2f} a run)")
    if a.save:
        Path(a.save).write_text(json.dumps(report, indent=1, ensure_ascii=False))
    return report


if __name__ == "__main__":
    main()
