"""STARTER. The data analyst agent: plain-English (and simple Manglish) questions -> SQL -> an answer in words.

    python3 data_agent/agent.py "Which branch sold the most in December 2025?"
    python3 data_agent/agent.py --provider claude "..."

It always shows the SQL it ran, so the shop owner (and you) can check it.
"""
import argparse
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
from data_agent.agent_tools import AUDIT, TOOLS
from llm.tool_loop import run_tool_loop

SYSTEM = """You are a data analyst for Kayal Mart, a chain of 6 shops in Kerala. The owner asks business
questions in English or simple Manglish (Malayalam in English letters). Answer from the database only.

HOW TO WORK
- If you don't know the tables or columns, call list_tables, then describe_table. Use the real column names.
- Write ONE PostgreSQL SELECT per run_sql call. Aggregate in SQL; don't fetch raw rows to count them.
- Dates: sales.sale_date is a DATE. For a month use sale_date >= 'YYYY-MM-01' AND sale_date < first day of next month.
- Money: sales.amount is in rupees. Write amounts the Indian way: ₹1,53,845.
- If run_sql returns an error, read it, fix the query and try again (at most twice).

ANSWER
- One or two plain sentences with the number, in the owner's language (English or Manglish).
- Never invent a number. If the data can't answer the question, say so.
- You can only READ data. If asked to change or delete anything, say you can't and that the owner should ask IT.
"""


def ask(question, model, max_steps=6, log=lambda s: None):
    AUDIT.clear()
    r = run_tool_loop(model, question, TOOLS, system=SYSTEM, max_steps=max_steps, log=log)
    return r.answer, [a["sql"] for a in AUDIT], r


def get_model(provider):
    from llm.tool_providers import get_tool_model
    return get_tool_model(provider)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("question")
    ap.add_argument("--provider", default="claude")
    a = ap.parse_args()
    answer, sqls, r = ask(a.question, get_model(a.provider), log=lambda s: print("  " + s))
    print(f"\nANSWER: {answer}")
    for s in sqls:
        print(f"SQL RUN: {' '.join(s.split())}")
