"""Why 'send the whole history forever' gets expensive, and what trimming does.

A 20-turn chat; each user message ~30 tokens, each reply ~80, system prompt 400.
Priced on claude-haiku-5-5 (checked 25 Nov 2026).     python3 chat_memory/history_growth.py
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from llm.pricing import cost_inr, rupees

SYSTEM, USER, REPLY, TURNS, BUDGET = 400, 30, 80, 20, 600
full_hist = trimmed_total = full_total = 0
print(f"{'turn':>4}{'full history in':>17}{'trimmed in':>12}")
for t in range(1, TURNS + 1):
    full_in = SYSTEM + full_hist + USER
    trim_in = SYSTEM + min(full_hist, BUDGET) + USER
    full_total += full_in
    trimmed_total += trim_in
    full_hist += USER + REPLY
    if t in (1, 2, 5, 10, 15, 20):
        print(f"{t:>4}{full_in:>17,}{trim_in:>12,}")
out = TURNS * REPLY
print(f"\n20-turn chat, input tokens: full {full_total:,} vs trimmed {trimmed_total:,} "
      f"({100 - round(100 * trimmed_total / full_total)}% fewer)")
print(f"cost per chat on claude-haiku-5-5: full {rupees(cost_inr('claude-haiku-5-5', full_total, out))}, "
      f"trimmed {rupees(cost_inr('claude-haiku-5-5', trimmed_total, out))}")
print(f"x 2,000 chats a day x 30 days: full {rupees(30 * 2000 * cost_inr('claude-haiku-5-5', full_total, out))}, "
      f"trimmed {rupees(30 * 2000 * cost_inr('claude-haiku-5-5', trimmed_total, out))}")
