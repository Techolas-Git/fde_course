"""FastAPI backend for the Nila Kart support assistant (M4.06–M4.07: prompt templates + triage).

    pip install fastapi uvicorn
    uvicorn support_assistant.server:app --reload --port 8000      (run from M4/)

The API key stays HERE, on the server. The browser only ever talks to /api/chat.
"""
import json
import os

from fastapi import FastAPI
from fastapi.responses import StreamingResponse
from pydantic import BaseModel

from llm import get_client
from .core import Conversations, reply_events
from .cost_log import CostLog

app = FastAPI(title="Nila Kart support assistant")
llm = get_client()                       # LLM_PROVIDER / LLM_MODEL from the environment
# M4.07: set TRIAGE_PROVIDER (e.g. replay, claude) to triage every message into validated JSON before the reply.
# Unset (as in M4.02–M4.05), the assistant just answers.
triage_llm = (get_client(os.getenv("TRIAGE_PROVIDER"), model=os.getenv("TRIAGE_MODEL") or None)
              if os.getenv("TRIAGE_PROVIDER") else None)
store = Conversations()
log = CostLog("cost_log.jsonl")


class ChatIn(BaseModel):
    conversation_id: str
    message: str


@app.post("/api/new")
def new_chat():
    return {"conversation_id": store.new()}


@app.post("/api/chat")
def chat(body: ChatIn):
    def ndjson():
        for event in reply_events(body.conversation_id, body.message, store, llm, log, triage_llm=triage_llm):
            yield json.dumps(event, ensure_ascii=False) + "\n"
    return StreamingResponse(ndjson(), media_type="application/x-ndjson")


@app.get("/api/costs")
def costs():
    return {"messages": len(log.rows), "total_inr": log.total_inr()}
