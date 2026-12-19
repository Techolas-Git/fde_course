"""Build-workspace check only. FastAPI could not be installed where this course was
built, so this serves the SAME core.reply_events() with Starlette (FastAPI is built on
Starlette, and fastapi.responses.StreamingResponse IS starlette's class).
Students run server.py with FastAPI.

    uvicorn support_assistant._starlette_check:app --port 8014
"""
import json
import os

from starlette.applications import Starlette
from starlette.responses import JSONResponse, StreamingResponse, FileResponse
from starlette.routing import Route
from starlette.staticfiles import StaticFiles
from starlette.routing import Mount

from llm import get_client
from .core import Conversations, reply_events
from .cost_log import CostLog

llm = get_client()
store = Conversations()
log = CostLog()
WEB = os.path.join(os.path.dirname(__file__), "web")


async def new_chat(request):
    return JSONResponse({"conversation_id": store.new()})


async def chat(request):
    body = await request.json()

    def ndjson():
        for event in reply_events(body["conversation_id"], body["message"], store, llm, log):
            yield json.dumps(event, ensure_ascii=False) + "\n"
    return StreamingResponse(ndjson(), media_type="application/x-ndjson")


async def costs(request):
    return JSONResponse({"messages": len(log.rows), "total_inr": log.total_inr()})


async def index(request):
    return FileResponse(os.path.join(WEB, "index.html"))

app = Starlette(routes=[Route("/api/new", new_chat, methods=["POST"]), Route("/api/chat", chat, methods=["POST"]),
                        Route("/api/costs", costs), Route("/", index), Mount("/dist", StaticFiles(directory=os.path.join(WEB, "dist")))])
