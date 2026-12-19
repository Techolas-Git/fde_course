"""Cost per customer per month, and a simple ROI case (M8.10).

The HR assistant is sold to companies (customers). For one customer:
    model    = questions a month x (input tokens x input price + output tokens x output price), less cache hits
    hosting  = this customer's share of Container Apps + registry (deploy/cost_estimate.py)
    tracing  = Langfuse units (about 4 per question: 1 trace + retrieval, generation, check observations)
    buffer   = 20% for retries, fallbacks to a dearer model, growth and price changes
Token counts come from the gateway's spend log (gateway/spend.jsonl), not from guesses.

Prices (checked): models from M4/llm/pricing.py (15 Dec 2026); Azure Container Apps 17 Dec 2026; Langfuse Cloud
17 Dec 2026 (Hobby free to 50k units/month; Core US$29 with 100k units, then US$8 per 100k). Rs 93 per US$.
"""
import json
import math
from dataclasses import dataclass

RS = 93.0
MODEL_PRICES = {"claude-haiku-5-5": (0.10, 0.50), "claude-sonnet-5-5": (2.00, 10.00),
                "gpt-6-luna": (0.10, 0.50), "gpt-6.1-terra": (1.00, 5.00)}      # US$ per 1M tokens in / out


@dataclass
class Customer:
    name: str
    employees: int
    active_share: float = 0.5           # employees who use it in a month
    questions_per_active_day: float = 1.0
    workdays: int = 22
    tokens_in: int = 350                # per question, from the spend log
    tokens_out: int = 25
    model: str = "claude-haiku-5-5"
    smart_share: float = 0.0            # share of questions sent to the bigger model
    smart_model: str = "claude-sonnet-5-5"
    cache_hit: float = 0.10             # share answered from the gateway cache
    hosting_rs: float = 600.0           # this customer's share of hosting a month
    tracing_units_per_q: int = 4


def tokens_from_spend_log(path):
    rows = [json.loads(line) for line in open(path, encoding="utf-8") if line.strip()]
    calls = [r for r in rows if r["served_by"] != "cache" and r.get("in")]
    return (round(sum(r["in"] for r in calls) / len(calls)), round(sum(r["out"] for r in calls) / len(calls)),
            round(sum(r["served_by"] == "cache" for r in rows) / len(rows), 2))


def _call_rs(model, tin, tout):
    pin, pout = MODEL_PRICES[model]
    return (tin * pin + tout * pout) / 1e6 * RS


def langfuse_rs(units):
    if units <= 50_000:
        return 0.0                                   # Hobby (2 users, 30 days of data: fine for a pilot)
    extra = max(0, units - 100_000)
    return (29 + math.ceil(extra / 100_000) * 8) * RS  # Core


def monthly(c: Customer, buffer=0.20):
    questions = c.employees * c.active_share * c.questions_per_active_day * c.workdays
    paid = questions * (1 - c.cache_hit)
    per_call = (1 - c.smart_share) * _call_rs(c.model, c.tokens_in, c.tokens_out) + \
        c.smart_share * _call_rs(c.smart_model, c.tokens_in, c.tokens_out)
    lines = {"model calls": paid * per_call, "hosting": c.hosting_rs,
             "tracing": langfuse_rs(questions * c.tracing_units_per_q)}
    sub = sum(lines.values())
    lines["buffer (20%)"] = sub * buffer
    total = sum(lines.values())
    return {"questions": round(questions), "lines": {k: round(v, 2) for k, v in lines.items()}, "total": round(total),
            "per_question": round(total / questions, 3) if questions else 0.0,
            "per_employee": round(total / c.employees, 2)}


def price_floor(cost_rs, margin=0.60):
    """The lowest price that still leaves the target gross margin (60% is common for software)."""
    return round(cost_rs / (1 - margin))


def roi(hr_questions_month, minutes_each, staff_cost_per_hour, deflection, running_rs, setup_rs):
    """Hours saved x cost of those hours, against running cost; payback = setup / net saving per month."""
    hours = hr_questions_month * deflection * minutes_each / 60
    saving = hours * staff_cost_per_hour
    net = saving - running_rs
    return {"hours_saved": round(hours, 1), "saving_rs": round(saving), "net_rs": round(net),
            "payback_months": round(setup_rs / net, 1) if net > 0 else None}


if __name__ == "__main__":
    import os
    import sys
    log = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), "sample_spend.jsonl")
    tin, tout, hit = tokens_from_spend_log(log)
    print(f"From the spend log: {tin} input + {tout} output tokens per question; cache hits {hit:.0%}")
    print("(a demo run; real traffic differs, so the model below assumes 10% cache hits)\n")
    customers = [Customer("Nilaveli (pilot)", 400, tokens_in=tin, tokens_out=tout),
                 Customer("Kayal Spices", 120, active_share=0.4, tokens_in=tin, tokens_out=tout, hosting_rs=400),
                 Customer("IT park tenant", 3000, active_share=0.6, questions_per_active_day=1.5,
                          tokens_in=tin, tokens_out=tout, smart_share=0.15, hosting_rs=2500)]
    print(f"{'Rs a month':<18}{'questions':>10}{'model':>7}{'hosting':>8}{'tracing':>8}{'buffer':>7}"
          f"{'TOTAL':>7}{'per q':>7}{'per emp':>8}{'floor':>8}")
    drivers = []
    for c in customers:
        m = monthly(c)
        drivers.append((c.name, max((k for k in m["lines"] if k != "buffer (20%)"), key=m["lines"].get)))
        L = m["lines"]
        print(f"{c.name:<18}{m['questions']:>10,}{L['model calls']:>7,.0f}{L['hosting']:>8,.0f}{L['tracing']:>8,.0f}"
              f"{L['buffer (20%)']:>7,.0f}{m['total']:>7,}{m['per_question']:>7}{m['per_employee']:>8}"
              f"{price_floor(m['total']):>8,}")
    print("\nBiggest driver: " + "; ".join(f"{n.split(' (')[0]} = {d}" for n, d in drivers) + ".")
    print("Tokens are cheap here: hosting dominates the small customers, tracing (Langfuse Core) the big one.\n")
    pilot = monthly(customers[0])["total"]
    r = roi(hr_questions_month=600, minutes_each=6, staff_cost_per_hour=450, deflection=0.6,
            running_rs=pilot, setup_rs=150_000)
    print("ROI for Nilaveli Softworks. Assumptions to agree with the HR head: 600 policy questions a month")
    print("reach HR, 6 minutes each, HR time Rs 450/hour, 60% answered without HR, setup Rs 1,50,000.")
    print(f"  HR hours saved {r['hours_saved']}/month · saving Rs {r['saving_rs']:,} · running Rs {pilot:,}")
    print(f"  net Rs {r['net_rs']:,}/month · payback {r['payback_months']} months")
