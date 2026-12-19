"""M6.01: what does embedding a client's documents cost in rupees?

Prices checked 17 Dec 2026 (OpenAI pricing page; unchanged since 3 Dec): text-embedding-3-small US$0.02 per 1M tokens,
text-embedding-3-large US$0.13 per 1M tokens; the Batch API halves both. Rate used: Rs 93 per US$ (course rate, 15 Dec 2026).
Rule of thumb for English: 1 token is about 4 characters (Malayalam needs several times more tokens).
"""
USD_INR = 93
MODELS = {"text-embedding-3-small": 0.02, "text-embedding-3-large": 0.13}


def tokens_for(pages, chars_per_page=3000, chars_per_token=4):
    return pages * chars_per_page / chars_per_token


def cost_inr(tokens, usd_per_million):
    return tokens / 1_000_000 * usd_per_million * USD_INR


if __name__ == "__main__":
    cases = [("HR policy assistant: 60 pages", 60),
             ("City travel guide: 400 pages of sources", 400),
             ("Big client: 50,000 pages (a bank's manuals)", 50_000)]
    print(f"{'job':45s} {'tokens':>12s} {'3-small':>10s} {'3-large':>10s}")
    for name, pages in cases:
        t = tokens_for(pages)
        print(f"{name:45s} {t:12,.0f} {'Rs ' + format(cost_inr(t, 0.02), ',.2f'):>10s} {'Rs ' + format(cost_inr(t, 0.13), ',.2f'):>10s}")
    q = 1000 * 30 * 20 / 4   # 1,000 questions a day x 30 days x 20 tokens each
    print(f"\nEmbedding 30,000 questions a month (about {q:,.0f} tokens): Rs {cost_inr(q, 0.02):.2f} with 3-small")
    print("Storage, not embedding, is usually the bigger cost at scale: 1536 numbers x 4 bytes = 6 KB per chunk.")
