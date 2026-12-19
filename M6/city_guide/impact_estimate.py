"""Impact analysis in numbers (M6.15): what the founder's change costs BEFORE you agree to it.

The change (from the M6 Role-play Kit): "a one-day plan for the traveller's budget and interests, every stop
sourced, in the traveller's language." Compare the current answer with three ways of doing the change:

  A  full:     4-6 stops, any interests, budget maths, Malayalam / Hindi / English replies
  B  smaller:  3 stops (morning, lunch, evening) from fixed categories, budget maths, English + Hindi only
  C  later:    release 2 - keep answering questions now, plan after the investor demo

  python3 city_guide/impact_estimate.py                 # the table for your change impact note
  python3 city_guide/impact_estimate.py --plans 0.3     # if 30% of questions become plan requests

Latency uses the same model as the eval runner (eval/runner.py); Rs uses the small-model prices from M6.10.
The extra golden questions and days of work are YOUR estimates: change them to match your team.
"""
import argparse, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "eval"))
from runner import modelled_latency, rupees

OPTIONS = {   # searches, llm calls, tokens in, tokens out, extra golden questions, build days, risk
    "now (one answer)": (1, 2, 1600, 60, 0, 0, "-"),
    "A full plan": (6, 5, 9000, 260, 15, 4, "slow: needs streaming; 3 languages"),
    "B smaller plan": (3, 3, 4800, 160, 10, 2, "3 stops; Malayalam in release 2"),
    "C release 2": (1, 2, 1600, 60, 0, 0, "no plan at the investor demo"),
}


def table(questions_per_day, plan_share):
    print(f"Assumptions: {questions_per_day} questions a day, {plan_share:.0%} of them become plan requests.\n")
    print(f"{'option':20} {'searches':>8} {'time (s)':>9} {'Rs/answer':>10} {'Rs/month':>9} {'+golden Qs':>10} "
          f"{'+days':>6}  risk")
    base = OPTIONS["now (one answer)"]
    base_rs = rupees(base[2], base[3])
    for name, (s, c, tin, tout, gq, days, risk) in OPTIONS.items():
        lat = modelled_latency({"searches": s, "llm_calls": c, "tokens_out": tout})
        rs = rupees(tin, tout)
        month = questions_per_day * 30 * ((1 - plan_share) * base_rs + plan_share * rs)
        flag = "  OVER 5 s" if lat > 5 else ""
        print(f"{name:20} {s:8} {lat:9.1f} {rs:10.4f} {month:9.0f} {gq:10} {days:6}  {risk}{flag}")
    print("\nRead it like the founder: A is what she asked for, but over the 5-second promise unless the plan streams")
    print("stop by stop; B fits the promise and the investor date; C is cheapest and riskiest for the demo.")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--questions", type=int, default=300)
    ap.add_argument("--plans", type=float, default=0.2, help="share of questions that become plan requests")
    a = ap.parse_args()
    table(a.questions, a.plans)
