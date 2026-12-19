"""The ₹ saving from prompt caching, per 1,000 chats and per month.

    python3 prompt_ops/caching/saving_calculator.py                      # 2,000 chats a day, 4 turns
    python3 prompt_ops/caching/saving_calculator.py --chats 500 --stable 3000

Each turn of a chat resends the stable prompt + the history + the new message.
With caching, the stable prompt is WRITTEN once per cache lifetime and READ after that.
We assume chats are spread through the day so the cache stays warm (a busy bot);
`--writes-per-day` sets how often the cache has to be rebuilt (default: every 5 min, 12 h a day).
"""
import argparse, os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from llm.caching import CACHE_CHECKED, CACHE_RULES, CacheUsage, cost_inr_cached
from llm.pricing import USD_TO_INR, rupees as _rupees


def rupees(x):
    return "₹0" if x == 0 else _rupees(x)


def month(model, a):
    stable_calls = a.chats * a.turns                      # every turn sends the stable part
    hist = sum(range(a.turns)) * (a.user + a.reply)      # history grows each turn
    new_in = a.turns * a.user + hist                      # the changing part, per chat
    out = a.turns * a.reply
    wmul, rmul, minimum, _ = CACHE_RULES[model]
    plain = cost_inr_cached(model, CacheUsage(a.stable * stable_calls + new_in * a.chats, 0, 0, out * a.chats))
    if a.stable < minimum:                                # too short: the provider won't cache it
        return plain * a.days, plain * a.days, "too short to cache"
    writes = min(a.writes_per_day, stable_calls)
    cached = cost_inr_cached(model, CacheUsage(new_in * a.chats, a.stable * writes,
                                               a.stable * (stable_calls - writes), out * a.chats))
    return plain * a.days, cached * a.days, ""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--chats", type=int, default=2000, help="chats per day")
    ap.add_argument("--turns", type=int, default=4)
    ap.add_argument("--stable", type=int, default=1602, help="tokens in the stable prompt")
    ap.add_argument("--user", type=int, default=30)
    ap.add_argument("--reply", type=int, default=80)
    ap.add_argument("--days", type=int, default=30)
    ap.add_argument("--writes-per-day", type=int, default=144)
    a = ap.parse_args()
    print(f"{a.chats:,} chats/day, {a.turns} turns, stable prompt {a.stable:,} tokens, {a.days} days")
    print(f"Cache rules checked {CACHE_CHECKED}; ₹{USD_TO_INR:.0f} per US$\n")
    print(f"{'model':23}{'no cache/mo':>13}{'cached/mo':>12}{'saving/mo':>12}{'saving':>8}{'per 1k chats':>14}")
    for m in CACHE_RULES:
        plain, cached, note = month(m, a)
        per1k = (plain - cached) / (a.chats * a.days) * 1000
        pct = f"{(plain - cached) / plain:.0%}" if plain else "-"
        print(f"{m:23}{rupees(plain):>13}{rupees(cached):>12}{rupees(plain - cached):>12}{pct:>8}{rupees(per1k):>14}  {note}")


if __name__ == "__main__":
    main()
