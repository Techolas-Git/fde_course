"""Measure time to first token (TTFT) and total time over several runs.

Users feel TTFT ("is it working?"); total time matters for long answers.
Report the median (typical) and the worst run, never just one lucky run.

    python3 choosing_models/latency.py --runs 5                 # fake model
    LLM_PROVIDER=gemini python3 choosing_models/latency.py --runs 10
"""
import argparse
import os
import statistics
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from llm import Message, StreamResult, get_client

ap = argparse.ArgumentParser()
ap.add_argument("--runs", type=int, default=5)
a = ap.parse_args()

llm = get_client()
ttft, total = [], []
for i in range(a.runs):
    res = StreamResult()
    for _ in llm.stream([Message("user", "How long does delivery take?")], result=res):
        pass
    ttft.append(res.first_token_seconds)
    total.append(res.seconds)
    print(f"run {i + 1}: first token {res.first_token_seconds:.2f} s, total {res.seconds:.2f} s")
print(f"\n{llm.provider}/{llm.model}: TTFT median {statistics.median(ttft):.2f} s (worst {max(ttft):.2f} s), "
      f"total median {statistics.median(total):.2f} s (worst {max(total):.2f} s)")
