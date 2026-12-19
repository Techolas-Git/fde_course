"""Prices in US dollars per 1 million tokens, and the cost of a call in rupees.

PRICES CHANGE. Every figure here was checked on 15 Dec 2026 on the providers'
own pricing pages. Check again before you quote a client, and update CHECKED.
"""
CHECKED = "15 Dec 2026"
USD_TO_INR = 93.0   # early December 2026 was about ₹92.5–93 per US$; use today's rate for a client

# model id: (input $ per 1M tokens, output $ per 1M tokens)
PRICES = {
    # Anthropic (platform.claude.com/docs/en/about-claude/pricing)
    "claude-haiku-5-5": (0.10, 0.50),    # prompts up to 100K tokens; $0.50 / $2.50 above that
    "claude-sonnet-5-5": (2.00, 10.00),
    "claude-opus-5-5": (4.00, 20.00),
    # OpenAI (developers.openai.com/api/docs/pricing, short-context Standard rates)
    "gpt-6-luna": (0.10, 0.50),
    "gpt-6.1-terra": (1.00, 5.00),
    "gpt-6.1-sol": (2.00, 10.00),
    # Google (ai.google.dev/gemini-api/docs/pricing, paid tier)
    "gemini-3.1-flash-lite": (0.25, 1.50),
    "gemini-2.5-flash": (0.30, 2.50),
    "gemini-3.5-flash": (1.50, 9.00),
    # the course's offline stand-in costs nothing
    "fake-model": (0.0, 0.0),
}


def cost_usd(model, input_tokens, output_tokens):
    pin, pout = PRICES[model]
    return input_tokens / 1_000_000 * pin + output_tokens / 1_000_000 * pout


def cost_inr(model, input_tokens, output_tokens, rate=USD_TO_INR):
    return cost_usd(model, input_tokens, output_tokens) * rate


def rupees(x):
    """Format a rupee amount: small amounts keep their paise."""
    if x < 1:
        return f"₹{x:.4f}"
    if x < 100:
        return f"₹{x:,.2f}"
    return "₹" + indian_commas(round(x))


def indian_commas(n: int) -> str:
    """12345678 -> '1,23,45,678' (lakhs and crores)."""
    s = str(int(n))
    if len(s) <= 3:
        return s
    head, tail = s[:-3], s[-3:]
    parts = []
    while len(head) > 2:
        parts.insert(0, head[-2:])
        head = head[:-2]
    if head:
        parts.insert(0, head)
    return ",".join(parts) + "," + tail


# Open models running on your own machine through Ollama (M4.08): no bill per call.
# That is NOT the same as free: you pay in hardware, electricity, setup time and speed.
LOCAL_MODELS = ("qwen3:4b", "llama3.2:3b", "gemma4:e2b", "gemma4:e4b", "qwen3:1.7b")
for _m in LOCAL_MODELS:
    PRICES[_m] = (0.0, 0.0)
