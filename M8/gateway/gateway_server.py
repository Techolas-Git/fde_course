"""The course gateway as an OpenAI-compatible server (same paths as the LiteLLM proxy):
    POST /v1/chat/completions   Bearer = a virtual key
    POST /key/generate          Bearer = the master key   {"key_alias", "max_budget" (Rs), "models"}
    GET  /health
    LITELLM_MASTER_KEY=... PROVIDER_A_URL=... python3 -m uvicorn gateway.gateway_server:app --port 4000
Pass {"metadata": {"cache_scope": "shared"}} in a request to allow caching it (see router.cache_key)."""
import os

from fastapi import FastAPI, Header, HTTPException
from pydantic import BaseModel

from gateway.router import Gateway, GatewayError, load_config

gw = Gateway(load_config(), spend_path=os.environ.get("SPEND_LOG", "gateway/spend.jsonl"))
app = FastAPI(title="Course LLM gateway (LiteLLM-shaped)")


class ChatRequest(BaseModel):
    model: str
    messages: list[dict]
    temperature: float | None = None
    metadata: dict | None = None


class KeyRequest(BaseModel):
    key_alias: str
    max_budget: float
    models: list[str] | None = None


def _bearer(h):
    return h[7:] if h.startswith("Bearer ") else ""


@app.post("/v1/chat/completions")
def chat(req: ChatRequest, authorization: str = Header(default="")):
    try:
        return gw.complete(_bearer(authorization), req.model, req.messages, (req.metadata or {}).get("cache_scope"))
    except GatewayError as e:
        raise HTTPException(e.status, str(e)) from None


@app.post("/key/generate")
def generate(req: KeyRequest, authorization: str = Header(default="")):
    if not gw.master_key or _bearer(authorization) != gw.master_key:
        raise HTTPException(401, "master key required")
    return {"key": gw.generate_key(req.key_alias, req.max_budget, req.models), "key_alias": req.key_alias,
            "max_budget": req.max_budget}


@app.get("/health")
def health():
    return {"status": "ok", "groups": sorted(gw.groups)}
