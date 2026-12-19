"""Check the judge before you trust it (M6.12, exercise E2).

20 answers were labelled pass/fail by a person who read the source (data/hr_eval/judge_check_20.json).
We ask two judges the same thing and count how often each agrees with the person:

  naive  - imitates an UNCHECKED LLM judge: likes long, confident answers and never opens the source
  course - the course judge: expert facts must be in the answer, and the cited source must support it

  python3 eval/judge_check.py            # agreement table + every disagreement
A real LLM judge (DeepEval, RAGAS or your own prompt) goes through the same check: label 20 answers yourself,
run the judge, and only use it if it agrees on (say) 18 or more. Write the agreement rate in your eval report.
"""
import json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
os.chdir(os.path.join(HERE, ".."))
from judge import NaiveJudge, has_fact
from ragkit.chunking import load_corpus, sections
from ragkit.citations import check_claim

REFUSAL = re.compile(r"(?i)couldn't find|can't say|not mentioned|not in the")


def source_text(src, docs):
    d = next(x for x in docs if x["doc"] == src["doc"])
    return next(s["text"] for s in sections(d) if s["section_no"] == src["section"])


def course_verdict(item, docs):
    ans = re.sub(r"\s*\[\d+\]", "", item["answer"])
    if item["source"] is None:                                   # nothing to find: only a refusal passes
        return ("pass", "refused") if REFUSAL.search(ans) else ("fail", "answered a question with no source")
    if REFUSAL.search(ans):
        return "fail", "refused but the answer exists"
    missing = [f for f in item["must_include"] if not has_fact(ans, f)]
    if missing:
        return "fail", f"expert fact missing: {', '.join(missing)}"
    verdict, why = check_claim(ans, source_text(item["source"], docs))
    return ("pass", "facts present, source supports it") if verdict != "NOT_SUPPORTED" else ("fail", why)


if __name__ == "__main__":
    items = json.load(open("data/hr_eval/judge_check_20.json"))
    docs = load_corpus("data/hr_corpus")
    naive = NaiveJudge()
    rows = []
    for it in items:
        nv, ns = naive.verdict(it["q"], it["answer"])
        cv, cwhy = course_verdict(it, docs)
        rows.append((it, nv, ns, cv, cwhy))
    agree_n = sum(r[1] == r[0]["human"] for r in rows)
    agree_c = sum(r[3] == r[0]["human"] for r in rows)
    print(f"{len(items)} answers labelled by a person ({sum(i['human'] == 'pass' for i in items)} pass, "
          f"{sum(i['human'] == 'fail' for i in items)} fail)")
    print(f"  naive judge agrees with the person on {agree_n}/{len(items)}")
    print(f"  course judge agrees with the person on {agree_c}/{len(items)}")
    fp = sum(r[1] == "pass" and r[0]["human"] == "fail" for r in rows)
    print(f"  naive judge passed {fp} answers the person failed (the dangerous kind)\n")
    print("Disagreements:")
    for it, nv, ns, cv, cwhy in rows:
        if nv != it["human"] or cv != it["human"]:
            words = len(it["answer"].split())
            print(f"  {it['id']} person={it['human']:4} naive={nv:4} ({ns:.2f}, {words} words) course={cv:4}  "
                  f"| {it['why']}")
            if cv != it["human"]:
                print(f"       course judge said: {cwhy}")
