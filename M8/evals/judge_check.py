"""Check the judge before CI trusts it (M8.11; the M6.12 habit, now a gate input).

1. AGREEMENT: 20 answers that a person labelled pass/fail after reading the source
   (data/hr_eval/judge_check_20.json). How often does each judge agree with the person?
2. SWAP TEST: show a pairwise judge the same two answers twice, in both orders. A fair judge picks the same
   answer both times. A judge with position bias changes its mind when the order changes.

    python3 evals/judge_check.py
Write the agreement rate and the swap result in your CI README. Use a judge only if it agrees on 18+ of 20.
"""
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent))
from hr_assistant.corpus import load_chunks  # noqa: E402
from judges import CourseJudge, CoursePairwise, NaiveJudge, is_refusal  # noqa: E402

CHUNKS = load_chunks()


def source_text(src):
    if not src:
        return []
    return [c["text"] for c in CHUNKS if c["doc"] == src["doc"] and c["section"].startswith(f"{src['section']}.")]


def rules_then_judge(item, judge):
    """What CI does: the RULES (expert facts present, refuse only when there is no source) then the judge."""
    ans = item["answer"]
    if item["source"] is None:
        return ("pass", "refused") if is_refusal(ans) else ("fail", "answered with no source")
    if is_refusal(ans):
        return "fail", "refused, but the answer exists"
    missing = [f for f in item["must_include"] if f.lower() not in ans.lower()]
    if missing:
        return "fail", f"rules: expert fact missing ({', '.join(missing)})"
    return judge.judge(item["q"], ans, source_text(item["source"]))


def main():
    items = json.loads((HERE.parent / "data" / "hr_eval" / "judge_check_20.json").read_text())
    naive, course = NaiveJudge(), CourseJudge()
    rows = []
    for it in items:
        ctx = source_text(it["source"])
        rows.append((it, naive.judge(it["q"], it["answer"])[0], course.judge(it["q"], it["answer"], ctx),
                     rules_then_judge(it, course)))
    n = len(items)
    agree = lambda k: sum((r[k] if k == 1 else r[k][0]) == r[0]["human"] for r in rows)   # noqa: E731
    print(f"1. Agreement with a person ({n} labelled answers: "
          f"{sum(i['human'] == 'pass' for i in items)} pass, {sum(i['human'] == 'fail' for i in items)} fail)")
    print(f"   naive judge (imitates an unchecked LLM judge)   {agree(1):>2}/{n}")
    print(f"   course judge alone (support check)              {agree(2):>2}/{n}")
    print(f"   rules + course judge (what CI runs)             {agree(3):>2}/{n}")
    dis = [(it, rj) for it, nv, cj, rj in rows if rj[0] != it["human"]]
    print("   Disagreements of 'rules + course judge':" + ("" if dis else " none"))
    for it, rj in dis:
        print(f"     {it['id']} person={it['human']} CI={rj[0]}: {rj[1]}  | {it['why']}")
    for it, nv, cj, rj in rows:
        if cj[0] != it["human"]:
            print(f"   The judge ALONE got {it['id']} wrong ({it['why']}); the rules caught it.")
    fp = sum(r[1] == "pass" and r[0]["human"] == "fail" for r in rows)
    print(f"   naive judge passed {fp} answers the person failed (the dangerous kind)")

    # 2. swap test: pair each good answer with a bad answer to the SAME question
    by_q = {}
    for it in items:
        by_q.setdefault(it["q"], []).append(it)
    pairs = [(g, b) for q, its in by_q.items() for g in its if g["human"] == "pass"
             for b in its if b["human"] == "fail"]
    cp = CoursePairwise()
    print(f"\n2. Swap test ({len(pairs)} pairs: a good and a bad answer to the same question, shown in both orders)")
    for name, fn in (("naive judge", lambda q, a, b, ctx: naive.prefer(q, a, b)),
                     ("course judge", lambda q, a, b, ctx: cp.prefer(q, a, b, ctx))):
        same, right = 0, 0
        for g, b in pairs:
            ctx = source_text(g["source"])
            w1 = g if fn(g["q"], g["answer"], b["answer"], ctx) == "first" else b
            w2 = b if fn(g["q"], b["answer"], g["answer"], ctx) == "first" else g
            same += w1 is w2
            right += (w1 is g) and (w2 is g)
        print(f"   {name:<13} same pick in both orders {same}/{len(pairs)} · picked the good answer both times "
              f"{right}/{len(pairs)}")
    print("   Consistent is not the same as right: two answers can both look supported (Rs 12 and Rs 6 per km are\n"
          "   both in the travel policy). Only the expert's must-include fact separates them.")
    print("\nVerdict: use 'rules + judge' in CI; never the unchecked judge. Re-run this check whenever you change "
          "the judge's model or prompt.")


if __name__ == "__main__":
    main()
