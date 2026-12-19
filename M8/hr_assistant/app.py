"""The HR policy assistant as a web service.

    uvicorn hr_assistant.app:app --port 8000          (dev: no sign-in, X-Dev-User picks a course user)
    APP_ENV=prod ... refuses to start without real secrets (hr_assistant/config.py)

Endpoints: GET /health (am I running?) · GET /ready (can I serve?) · GET /whoami · POST /ask {"question": ...}
Every /ask: who are you (authentication) → which groups (authorisation, from OUR user list) → rate limit →
daily rupee cap → answer → a log line WITHOUT the question text or the email (M8.06, M8.15).
"""
import hashlib
import json
import logging
import os
import sys
import time

import httpx
from fastapi import Depends, FastAPI, HTTPException, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field

from auth import api_keys, easyauth
from auth.users import lookup
from auth.verify import AuthError, verify
from hr_assistant import config
from hr_assistant.answer import ask
from hr_assistant.corpus import load_chunks
from hr_assistant.model_client import ModelError
from hr_assistant.search import Index
from ratelimit.spend import DailySpend
from ratelimit.resp import MiniRedis
from ratelimit.token_bucket import MemoryBucket, RedisBucket
from tracing import get_client, hash_user, langfuse_propagate

log = logging.getLogger("hr")
logging.basicConfig(stream=sys.stdout, level=logging.INFO, format="%(message)s")


class Question(BaseModel):
    question: str = Field(min_length=3, max_length=500)


def _uid(email):
    return hashlib.sha256(email.encode()).hexdigest()[:12]        # logs carry a pseudonym, not the email


def create_app(settings=None, jwks_provider=None, bucket=None, key_store=None, prompt_registry=None):
    s = settings or config.load()
    if s.auth_mode == "easyauth" and not s.is_prod:
        raise config.ConfigError("AUTH_MODE=easyauth only behind Azure's sign-in (APP_ENV=prod)")
    index = Index(load_chunks())
    if bucket is None:
        cap = max(5, s.rate_per_minute // 2)
        bucket = (RedisBucket(MiniRedis(s.redis_url), cap, s.rate_per_minute) if s.redis_url
                  else MemoryBucket(capacity=cap, per_minute=s.rate_per_minute))
    spend = DailySpend(s.daily_rupee_cap)
    registry = prompt_registry
    if s.prompt_label and registry is None:
        from prompts.registry import Registry
        registry = Registry(s.prompt_dir or None)          # caches each prompt for 30 s
    keys = key_store if key_store is not None else json.loads(os.environ.get("API_KEYS_JSON", "{}"))
    _jwks = {"value": None, "at": 0}

    def get_jwks():
        if jwks_provider:
            return jwks_provider()
        if not _jwks["value"] or time.time() - _jwks["at"] > 600:
            _jwks["value"] = httpx.get(s.idp_issuer + "/jwks.json", timeout=5).json()
            _jwks["at"] = time.time()
        return _jwks["value"]

    app = FastAPI(title="HR policy assistant (Nilaveli Softworks, course data)")
    log.info(json.dumps({"event": "start", "settings": config.describe(s), "chunks": len(index.chunks)}))

    def identity(request: Request):
        h = request.headers
        email = None
        if s.auth_mode == "none":
            email = h.get("x-dev-user", "anu@nilaveli.example")
        elif s.auth_mode == "easyauth":
            p = easyauth.principal(h)
            email = p and p["email"]
        else:
            if h.get("x-api-key"):
                email = api_keys.check(h["x-api-key"], keys, s.api_key_pepper)
            elif h.get("authorization", "").startswith("Bearer ") and s.auth_mode == "course":
                try:
                    email = verify(h["authorization"][7:], get_jwks(), s.idp_issuer, s.idp_audience)["email"]
                except AuthError as e:
                    raise HTTPException(401, f"not signed in: {e}", headers={"WWW-Authenticate": "Bearer"})
        if not email:
            raise HTTPException(401, "not signed in", headers={"WWW-Authenticate": "Bearer"})
        user = lookup(email)
        if user is None:
            raise HTTPException(403, "signed in, but not a Nilaveli Softworks user")    # 401 = who are you? 403 = not allowed
        return {"email": email.lower(), **user}

    @app.get("/health")
    def health():
        return {"status": "ok"}

    @app.get("/ready")
    def ready():
        ok = len(index.chunks) > 0
        return JSONResponse({"ready": ok, "chunks": len(index.chunks)}, status_code=200 if ok else 503)

    @app.get("/whoami")
    def whoami(user=Depends(identity)):
        return {"name": user["name"], "groups": user["groups"]}

    @app.post("/ask")
    def ask_endpoint(q: Question, user=Depends(identity)):
        uid = _uid(user["email"])
        ok, wait = bucket.take(uid)
        if not ok:
            raise HTTPException(429, f"too many questions; try again in {wait} s", headers={"Retry-After": str(wait)})
        if not spend.allowed(uid, estimate=0.01):
            raise HTTPException(429, "daily limit for this user reached; it resets at midnight")
        t0 = time.perf_counter()
        lf = get_client()                                # M8.12: one trace per question (TRACING=jsonl or langfuse)
        with langfuse_propagate(user_id=hash_user(user["email"]), tags=["hr-assistant", s.app_env]), \
                lf.start_as_current_observation(as_type="span", name="ask", input={"question": q.question},
                                                metadata={"route": "/ask"}) as root:
            try:
                from dataclasses import replace
                from ops.flags import Flags                  # M8.17: read on every request, no deploy needed
                s_req = replace(s, model_name="course-large") if Flags().on("smart_model") else s
                if registry:
                    p = registry.get("hr-answer", label=s.prompt_label)
                    res = ask(s_req, index, user, q.question, system=p.text, prompt_version=f"hr-answer v{p.version}")
                else:
                    res = ask(s_req, index, user, q.question)
            except ModelError as e:
                root.update(level="ERROR", status_message=str(e))
                log.info(json.dumps({"event": "ask", "user": uid, "error": str(e)}))
                raise HTTPException(503, "the assistant is busy; please try again in a minute")
            root.update(output={"answer": res["answer"], "refused": res["refused"], "sources": len(res["sources"])},
                        metadata={"prompt": res["prompt_version"], "route": "/ask"},
                        cost_details={"total_rs": res["rupees"]})
        total = spend.record(uid, res["rupees"])
        line = {"event": "ask", "user": uid, "ms": round((time.perf_counter() - t0) * 1000), "refused": res["refused"],
                "tokens": res["usage"].get("total_tokens", 0), "rupees": res["rupees"], "rupees_today": total,
                "prompt": res["prompt_version"]}
        if s.log_questions:
            line["question"] = q.question
        log.info(json.dumps(line))
        out = {k: res[k] for k in ("answer", "sources", "refused")}
        out["prompt"] = res["prompt_version"]
        return out

    return app


app = create_app() if os.environ.get("HR_APP_NO_AUTOLOAD") != "1" else None
