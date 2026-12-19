"""What will this chatbot cost a client per conversation, per day and per month, in ₹?

    python3 choosing_models/cost_calculator.py                       # the Nila Kart example
    python3 choosing_models/cost_calculator.py --chats 2000 --turns 4 --lang ml

How a chat's tokens add up: every turn resends the system prompt and the whole
history so far (the API has no memory), so input tokens grow turn by turn.
"""
import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from llm.pricing import CHECKED, LOCAL_MODELS, PRICES, USD_TO_INR, cost_inr, rupees

# Malayalam in its own script needs about 2x the tokens of the same English text on a
# modern tokenizer (arXiv 2611.13058: 1.95x on GPT-4o's o200k tokenizer; older ones
# are far worse). Measure your own messages with the API's usage numbers.
LANG_FACTOR = {"en": 1.0, "ml": 2.0}


def conversation_tokens(turns, system_tokens, user_tokens, reply_tokens, factor=1.0):
    """Total (input, output) tokens for one conversation of `turns` user messages."""
    tin = tout = 0
    history = 0
    for _ in range(turns):
        u, r = user_tokens * factor, reply_tokens * factor
        tin += system_tokens + history + u      # system + everything so far + new message
        tout += r
        history += u + r
    return round(tin), round(tout)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--chats", type=int, default=2000, help="conversations per day")
    ap.add_argument("--turns", type=int, default=4, help="user messages per conversation")
    ap.add_argument("--system", type=int, default=400, help="system prompt tokens")
    ap.add_argument("--user", type=int, default=30, help="tokens per user message (English)")
    ap.add_argument("--reply", type=int, default=80, help="tokens per reply (English)")
    ap.add_argument("--lang", choices=LANG_FACTOR, default="en")
    ap.add_argument("--days", type=int, default=30)
    a = ap.parse_args()

    tin, tout = conversation_tokens(a.turns, a.system, a.user, a.reply, LANG_FACTOR[a.lang])
    print(f"One conversation ({a.turns} turns, {a.lang}): {tin:,} input + {tout:,} output tokens")
    print(f"{a.chats:,} chats/day x {a.days} days.  Prices checked {CHECKED}, ₹{USD_TO_INR:.0f} per US$\n")
    print(f"{'model':24}{'per chat':>11}{'per day':>11}{'per month':>12}")
    for model in [m for m in PRICES if m != "fake-model" and m not in LOCAL_MODELS]:   # hosted models only
        per_chat = cost_inr(model, tin, tout)
        print(f"{model:24}{rupees(per_chat):>11}{rupees(per_chat * a.chats):>11}"
              f"{rupees(per_chat * a.chats * a.days):>12}")


if __name__ == "__main__":
    main()
