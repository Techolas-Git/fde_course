"""M4.07 demo step: the support assistant now triages each message BEFORE it answers.

    python3 structured_demos/support_with_triage.py
Triage uses the recorded hosted sample (replay); the reply uses the offline fake model.
With keys: TRIAGE_PROVIDER=claude LLM_PROVIDER=claude uvicorn support_assistant.server:app
"""
import os
import sys

os.environ.setdefault("SUPPORT_PROMPT_VERSION", "v3")     # the M4.06 template, as in .env.example
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from llm import get_client
from support_assistant.core import Conversations, reply_events
from support_assistant.cost_log import CostLog

store, log = Conversations(), CostLog()
cid = store.new()
chat_llm = get_client("fake", first_token_delay=0, per_token_delay=0)
for ev in reply_events(cid, "Where is my order NK-1042? It's been 5 days.", store, chat_llm, log,
                       triage_llm=get_client("replay")):
    if ev["type"] == "delta":
        print(ev["text"], end="")
    elif ev["type"] == "triage":
        print("triage:", {k: v for k, v in ev.items() if k != "type"})
    else:
        print(f"\ndone: prompt {ev['prompt_version']}, {ev['input_tokens']} tokens in")
