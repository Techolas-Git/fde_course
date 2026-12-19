"""Exercise 10 and 13: what does a workflow cost per month, in rupees?
Run: python3 cost_calculator.py
Platform prices were checked on 2 Dec 2026 and n8n's again on 15 Dec 2026 (sources in the Learner Notes). Re-check before you quote a client.
"""
USD_INR, EUR_INR = 93.0, 101.0          # course rates, checked 15 Dec 2026 (use the day's rate for a client)

# ---------- LLM cost per run (Exercise 10) ----------
MODEL = "claude-haiku-5-5"
IN_PER_M, OUT_PER_M = 0.10, 0.50          # US$ per 1 million tokens (course price sheet, M4.03)
TOKENS_IN, TOKENS_OUT = 450, 120          # one reply: prompt + enquiry in, ~80-word email out


def llm_inr_per_run(tin=TOKENS_IN, tout=TOKENS_OUT):
    usd = tin / 1e6 * IN_PER_M + tout / 1e6 * OUT_PER_M
    return usd * USD_INR


per_run = llm_inr_per_run()
print(f"LLM ({MODEL}): {TOKENS_IN} in + {TOKENS_OUT} out tokens")
print(f"  per run        Rs {per_run:.4f}")
print(f"  per 1,000 runs Rs {per_run * 1000:.2f}")
print(f"  Malayalam uses ~3x the tokens -> per 1,000 runs Rs {llm_inr_per_run(TOKENS_IN * 3, TOKENS_OUT * 3) * 1000:.2f}")

# ---------- Platforms for 3,000 enquiries a month (Exercise 13) ----------
ENQUIRIES = 3000
# the lead workflow: trigger -> check (code) -> LLM -> Gmail -> Sheets  (4 action steps after the trigger)
ACTION_STEPS = 4
llm_month = per_run * ENQUIRIES

n8n_cloud = ("n8n Cloud Pro (10k executions)", 60 * EUR_INR, "1 execution per enquiry = 3,000; Starter (2,500) is too small")
n8n_self = ("n8n self-hosted Community", 0.0, "licence free (Sustainable Use License); you pay a server ~Rs 500-1,000 and someone's time")
zap_tasks = ENQUIRIES * ACTION_STEPS          # triggers are free; code + AI + Gmail + Sheets each use a task
zapier = (f"Zapier Pro ({zap_tasks:,} tasks, 20k tier)", 283.50 * USD_INR, "monthly billing; $189/mo if paid yearly")
make_credits = ENQUIRIES * (ACTION_STEPS + 1)  # Make also counts the trigger module
make = (f"Make Core ({make_credits:,} credits)", 10.59 * USD_INR * make_credits / 10000, "estimate: $10.59 per 10,000 credits, scaled; confirm in Make's calculator")

print(f"\nSame workflow, {ENQUIRIES:,} enquiries a month (LLM adds Rs {llm_month:.0f} on every platform):")
for name, inr, note in [n8n_self, make, n8n_cloud, zapier]:
    print(f"  {name:44s} Rs {inr:>8,.0f} /month   {note}")
