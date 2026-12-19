"""Monthly running cost in rupees, for the design doc (M6.11) and the handover doc (M6.15).

  python3 city_guide/cost_month.py                       # the Kaayal Trails example
  python3 city_guide/cost_month.py --questions 600 --hosting 800

Every number is an assumption: write the assumptions next to the total, so the founder can change them.
Prices: small answer model US$0.10 in / US$0.50 out per 1M tokens, embeddings US$0.02 per 1M tokens
(the M6.01 and M6.10 prices, checked for the course; Rs 93 per US$). Check them again before you send the doc.
"""
import argparse

USD_INR = 93


def monthly(questions_per_day, tokens_in=1600, tokens_out=120, calls=2, reingest_words=60000, hosting_rs=0,
            eval_runs=4, eval_questions=48, judge_rs_per_q=0.98):
    q = questions_per_day * 30
    answer = q * (tokens_in * 0.10 + tokens_out * 0.50) / 1e6 * USD_INR
    extra_calls = q * (calls - 1) * (300 * 0.10 + 30 * 0.50) / 1e6 * USD_INR     # small calls: filters, rewrite
    embed = q * 30 * 0.02 / 1e6 * USD_INR + reingest_words * 1.3 * 0.02 / 1e6 * USD_INR * 4  # questions + 4 re-ingests
    evals = eval_runs * eval_questions * judge_rs_per_q
    total = answer + extra_calls + embed + hosting_rs + evals
    return {"questions per month": q, "answering": answer, "small extra calls": extra_calls, "embeddings": embed,
            "evaluation runs (LLM judge)": evals, "hosting": hosting_rs, "total": total}


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--questions", type=int, default=300, help="questions per day")
    ap.add_argument("--hosting", type=float, default=0, help="Rs per month for the server (0 = free tier)")
    a = ap.parse_args()
    m = monthly(a.questions, hosting_rs=a.hosting)
    print(f"Assumptions: {a.questions} questions a day; about 1,600 tokens in and 120 out per answer;")
    print(f"  2 model calls per question; 4 re-ingests and 4 evaluation runs a month; hosting Rs {a.hosting:,.0f}.")
    for k, v in m.items():
        print(f"  {k:28} {v:>10,.0f}" if k == "questions per month" else f"  {k:28} Rs {v:>8,.2f}")
