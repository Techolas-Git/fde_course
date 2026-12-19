# F2.09 · what does a call cost? Prices change: check the provider's pricing page before you use these.
# Claude Haiku 5.5 list price (Oct 2026, prompts up to 100K tokens): $0.10 per million input tokens,
# $0.50 per million output tokens. Exchange rate used: ₹94 per US dollar (mid-Nov 2026, rounded).
IN_USD_PER_M, OUT_USD_PER_M, INR_PER_USD = 0.10, 0.50, 94


def cost_inr(input_tokens: int, output_tokens: int) -> float:
    usd = input_tokens / 1_000_000 * IN_USD_PER_M + output_tokens / 1_000_000 * OUT_USD_PER_M
    return usd * INR_PER_USD


one = cost_inr(600, 900)          # a typical 3-day meal plan request
print(f"one meal plan:            ₹{one:.4f}")
print(f"1,000 meal plans:         ₹{one * 1000:.2f}")
print(f"30 students x 50 calls:   ₹{one * 30 * 50:.2f}")
print(f"no max_tokens, 8,000 out: ₹{cost_inr(600, 8000):.4f} per call")
