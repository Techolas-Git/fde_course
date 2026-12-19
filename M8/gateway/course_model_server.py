"""An OpenAI-compatible HTTP server for the course model, so the app (and LiteLLM in M8.08) can call it exactly
like a real provider:  POST /v1/chat/completions,  GET /v1/models.

    uvicorn gateway.course_model_server:app --port 8100
It checks the Bearer key like a provider would. COURSE_MODEL_KEY sets the key (default 'course-key').
FAIL_RATE=0.3 makes 30% of calls return 503 (for the fallback demo in M8.08).
"""
import os
import random

from fastapi import FastAPI, Header, HTTPException
from pydantic import BaseModel

from gateway.course_model import complete

app = FastAPI(title="Course model server (OpenAI-compatible)")
MODELS = ["course-small", "course-large"]


class ChatRequest(BaseModel):
    model: str
    messages: list[dict]
    temperature: float | None = None


@app.get("/v1/models")
def models():
    return {"object": "list", "data": [{"id": m, "object": "model", "owned_by": "course"} for m in MODELS]}


@app.post("/v1/chat/completions")
def chat(req: ChatRequest, authorization: str = Header(default="")):
    if authorization != f"Bearer {os.environ.get('COURSE_MODEL_KEY', 'course-key')}":
        raise HTTPException(401, "invalid api key")
    if req.model not in MODELS:
        raise HTTPException(404, f"model {req.model} not found")
    if random.random() < float(os.environ.get("FAIL_RATE", "0")):
        raise HTTPException(503, "course model overloaded (simulated)")
    return complete(req.model, req.messages)


@app.get("/health")
def health():
    return {"status": "ok"}
