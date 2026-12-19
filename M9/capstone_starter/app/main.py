"""The capstone's web app (FastAPI). Same shape as M8: /health (alive), /ready (can reach the partner's system),
/ask (one request through the platform). Sign-in and rate limits come from M8.05 when you deploy.

    CASE=retail uvicorn app.main:app --port 8000      (run from capstone_starter/)
"""
import os
import sys
from pathlib import Path

M9 = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(M9), str(M9 / "shared"), str(Path(__file__).resolve().parents[1])]
from fastapi import FastAPI, HTTPException   # noqa: E402
from pydantic import BaseModel               # noqa: E402

from app.platform import Platform            # noqa: E402

app = FastAPI(title="Capstone (walking skeleton)")
_platform = None


def platform():
    global _platform
    if _platform is None:
        _platform = Platform(os.environ.get("CASE", "retail"))
    return _platform


class Ask(BaseModel):
    message: str
    user: str = "anonymous"


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/ready")
def ready():
    try:
        n = len(platform().link.tools())
    except Exception as e:                    # the partner's system is not reachable
        raise HTTPException(503, f"partner system not reachable: {type(e).__name__}")
    return {"status": "ready", "case": platform().slug, "tools": n}


@app.post("/ask")
def ask(body: Ask):
    if not body.message.strip() or len(body.message) > 2000:
        raise HTTPException(400, "message must be 1-2000 characters")
    return platform().handle(body.message, body.user)
