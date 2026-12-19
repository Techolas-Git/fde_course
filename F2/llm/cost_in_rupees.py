# F2.09 · what does a call cost? Prices change: check the provider's pricing page before you use these.
# In class you use the FREE tier: ₹0, but with daily limits, and Google may use free-tier prompts to
# improve its products (so: course-made data only). A real client app runs on the PAID tier:
# Gemini 3.8 Flash list price from 1 Jan 2027: $1.50 per million input tokens, $7.50 per million output
# tokens ("thinking" tokens are billed as output). Exchange rate used: ₹94 per US dollar (Nov 2026, rounded).
IN_USD_PER_M, OUT_USD_PER_M, INR_PER_USD = 1.50, 7.50, 94


def cost_inr(input_tokens: int, output_tokens: int) -> float:
    usd = input_tokens / 1_000_000 * IN_USD_PER_M + output_tokens / 1_000_000 * OUT_USD_PER_M
    return usd * INR_PER_USD


one = cost_inr(600, 900)          # a typical 3-day meal plan request
print(f"one meal plan:            ₹{one:.4f}")
print(f"1,000 meal plans:         ₹{one * 1000:.2f}")
print(f"30 students x 50 calls:   ₹{one * 30 * 50:.2f}")
print(f"no max_tokens, 8,000 out: ₹{cost_inr(600, 8000):.4f} per call")
