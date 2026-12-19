"""The support assistant's brain (M4.02–M4.05), upgraded in M4.06–M4.07:

- M4.06: the system prompt comes from a versioned template (prompts/support_system/vN.md)
         and the context is built in a fixed order within a budget (context.py).
- M4.07: every message is first TRIAGED into validated JSON (intent, order ID, language,
         needs_human). M4.11 (tool calling) uses the order ID to call the order-lookup tool.

reply_events() yields small dicts that the server sends as NDJSON:
    {"type": "triage", "intent": "order_status", "order_id": "NK-1042", ...}   (if a triage model is given)
    {"type": "delta", "text": "..."}                                              many
    {"type": "done", "input_tokens": ..., "cost_inr": ..., "prompt_version": "v3"}
"""
import os
import uuid

from llm import LLMError, Message, StreamResult
from structured import ExtractionFailed
from structured.tasks import triage as run_triage
from .context import build_context
from .cost_log import CostLog
from .policy import STORE_POLICY
from .prompting import system_prompt

# "policy" = the M4.02–M4.05 system prompt in policy.py. From M4.06 set SUPPORT_PROMPT_VERSION=v3 (see .env.example).
PROMPT_VERSION = os.getenv("SUPPORT_PROMPT_VERSION", "policy")


class Conversations:
    """In-memory store: conversation id -> list of Messages. (The practice project uses PostgreSQL.)"""
    def __init__(self):
        self.chats = {}

    def new(self):
        cid = uuid.uuid4().hex[:8]
        self.chats[cid] = []
        return cid

    def get(self, cid):
        return self.chats.setdefault(cid, [])


def reply_events(cid, user_text, store: Conversations, llm, log: CostLog, memory=True, max_history_tokens=1500,
                 triage_llm=None, customer=None, summary=""):
    history = store.get(cid)
    if triage_llm is not None:
        try:
            t = run_triage(triage_llm, user_text, log=lambda *_: None).value
            yield {"type": "triage", **t.model_dump(mode="json")}
        except (ExtractionFailed, LLMError):
            yield {"type": "triage", "intent": "unknown"}      # answer anyway; never block the customer
    earlier = history if memory else []
    instructions = STORE_POLICY if PROMPT_VERSION == "policy" else system_prompt(PROMPT_VERSION)
    ctx = build_context(instructions, customer, summary, earlier, user_text,
                        budget=max_history_tokens + 1000)
    res = StreamResult()
    try:
        for piece in llm.stream(ctx.messages, system=ctx.system, result=res):
            yield {"type": "delta", "text": piece}
    except LLMError as e:
        yield {"type": "error", "message": "Sorry, the assistant is busy. Please try again in a minute.",
               "detail": type(e).__name__}
        return
    history += [Message("user", user_text), Message("assistant", res.text)]
    row = log.add(cid, res.model, res.input_tokens, res.output_tokens)
    yield {"type": "done", "input_tokens": res.input_tokens, "output_tokens": res.output_tokens,
           "cost_inr": row["cost_inr"], "first_token_seconds": res.first_token_seconds,
           "sent_messages": len(ctx.messages), "conversation_total_inr": log.total_inr(cid),
           "prompt_version": PROMPT_VERSION}
