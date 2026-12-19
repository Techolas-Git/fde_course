"""The API has no memory. Send only the new message and the model forgets;
send the history and it 'remembers'.      python3 chat_memory/memory_demo.py
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from llm import get_client
from support_assistant.core import Conversations, reply_events
from support_assistant.cost_log import CostLog

llm = get_client("fake", first_token_delay=0, per_token_delay=0)
for memory in (False, True):
    store, log = Conversations(), CostLog()
    cid = store.new()
    print(f"--- memory={'ON (resend history)' if memory else 'OFF (send only the new message)'}")
    for text in ["Hi, my name is Anjali.", "Do you remember my name?"]:
        events = list(reply_events(cid, text, store, llm, log, memory=memory))
        reply = "".join(e["text"] for e in events if e["type"] == "delta")
        done = events[-1]
        print(f"user: {text}\nbot : {reply}   [sent {done['sent_messages']} message(s), {done['input_tokens']} input tokens]")
