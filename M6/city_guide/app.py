"""The city guide as a small web API, ready to deploy (M6.20): rate limits, a daily spending cap, streaming plans.

  uvicorn city_guide.app:app --port 8000                   # from the M6 folder (GUIDE=my_guide PLANNER=my_planner)
  curl "localhost:8000/ask?q=Is+the+ferry+running+at+4+pm"
  curl -N "localhost:8000/plan?q=Friday,+2+adults,+budget+Rs+1500,+history"   # stops arrive one by one
  curl localhost:8000/health

Guardrails for a public link (an LLM key behind a public URL is an open wallet):
  RATE_LIMIT_PER_MIN  questions per minute from one address (default 10); more gets HTTP 429 and a polite message
  SPEND_CAP_RS        rupees a day for the whole app (default 50); past it, answers stop until midnight IST with a
                      polite message. Set a cap in the provider's console too: this one only counts what the app sees.
Set them in .env on the server, never in the code; .env is in .gitignore.
"""
import importlib, json, os, sys, time
from collections import defaultdict, deque
from datetime import datetime, timedelta, timezone
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, ".."))
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse, StreamingResponse
from ragkit.agent import rupees

IST = timezone(timedelta(hours=5, minutes=30))
RATE = int(os.environ.get("RATE_LIMIT_PER_MIN", "10"))
CAP = float(os.environ.get("SPEND_CAP_RS", "50"))
BUSY = "Lots of questions right now - please try again in a minute."
CAPPED = "The guide has answered its share of questions for the day. Please message the Kaayal Trails team on WhatsApp."

app = FastAPI(title="Kaayal Trails city guide")
guide = importlib.import_module(os.environ.get("GUIDE", "my_guide")).GUIDE()
planner = importlib.import_module(os.environ.get("PLANNER", "my_planner")).PLANNER()
seen = defaultdict(deque)                            # address -> times of recent questions
spend = {"day": None, "rs": 0.0}


def today():
    return datetime.now(IST).date().isoformat()


def limited(addr, now=None):
    now = now or time.time()
    q = seen[addr]
    while q and now - q[0] > 60:
        q.popleft()
    if len(q) >= RATE:
        return True
    q.append(now)
    return False


def over_cap():
    if spend["day"] != today():
        spend.update(day=today(), rs=0.0)
    return spend["rs"] >= CAP


def charge(rec):
    spend["rs"] += rupees(rec.get("tokens_in", 0), rec.get("tokens_out", 0))


@app.get("/health")
def health():
    over_cap()
    return {"ok": True, "spent_today_rs": round(spend["rs"], 4), "cap_rs": CAP, "rate_limit_per_min": RATE}


@app.get("/ask")
def ask(q: str, request: Request):
    if limited(request.client.host):
        return JSONResponse({"answer": BUSY}, status_code=429)
    if over_cap():
        return JSONResponse({"answer": CAPPED}, status_code=503)
    rec = guide.answer({"q": q})
    charge(rec)
    return {"answer": rec["answer"], "refused": rec["refused"]}


@app.get("/plan")
def plan(q: str, request: Request):
    """Streams the plan line by line, so the first stop is on the phone while the rest is still coming."""
    if limited(request.client.host):
        return JSONResponse({"answer": BUSY}, status_code=429)
    if over_cap():
        return JSONResponse({"answer": CAPPED}, status_code=503)
    rec = planner.plan(q)
    charge(rec)

    def lines():
        for m in rec.get("progress", []):
            yield json.dumps({"progress": m}) + "\n"
        for line in rec["text"].splitlines():
            yield json.dumps({"line": line}) + "\n"
    return StreamingResponse(lines(), media_type="application/x-ndjson")
