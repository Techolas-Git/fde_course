"""Stream a reply to the terminal and measure time to first token (TTFT).

    python3 apis/stream_terminal.py            # uses LLM_PROVIDER (default: fake)
    LLM_PROVIDER=claude python3 apis/stream_terminal.py
"""
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from llm import Message, StreamResult, get_client

llm = get_client()
res = StreamResult()
t0 = time.perf_counter()
for piece in llm.stream([Message("user", "How long does delivery take?")],
                        system="You are Nila Kart's support assistant.", result=res):
    print(piece, end="", flush=True)        # flush=True: show each piece now, don't wait for a full line
print()
print(f"provider={res.provider} first token after {res.first_token_seconds:.2f} s, "
      f"finished after {res.seconds:.2f} s, {res.output_tokens} output tokens")
