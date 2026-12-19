"""To-do API, production-ready version (F2.13).
Changes from the F2.08 version: settings from env, /health, CORS for the real frontend, logging, rate limit."""
import logging
from contextlib import asynccontextmanager

import psycopg
from fastapi import Depends, FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from app.ratelimit import RateLimiter
from app.settings import load_settings

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
log = logging.getLogger("todo")

settings = load_settings()
limiter = RateLimiter(settings.rate_limit_per_minute)


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Runs once when the server starts: log the settings (no secrets) and make sure the table exists
    log.info("Starting in %s mode; CORS allows %s", settings.environment, settings.frontend_origin)
    with psycopg.connect(settings.database_url) as conn:
        conn.execute("CREATE TABLE IF NOT EXISTS todos (id SERIAL PRIMARY KEY, title TEXT NOT NULL, done BOOLEAN NOT NULL DEFAULT FALSE)")
    yield


app = FastAPI(title="To-do API", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.frontend_origin],  # the real frontend URL, never "*"
    allow_methods=["GET", "POST", "PATCH", "DELETE"],
    allow_headers=["Content-Type"],
)


def get_conn():
    with psycopg.connect(settings.database_url) as conn:
        yield conn


def rate_limit(request: Request):
    ip = request.client.host if request.client else "unknown"
    if not limiter.allow(ip):
        raise HTTPException(status_code=429, detail="Too many requests. Please wait a minute.")


class TodoIn(BaseModel):
    title: str = Field(min_length=1, max_length=200)


class TodoPatch(BaseModel):
    done: bool


@app.get("/health")
def health(conn=Depends(get_conn)):
    conn.execute("SELECT 1")
    return {"status": "ok", "database": "ok", "environment": settings.environment}


@app.get("/todos")
def list_todos(conn=Depends(get_conn)):
    rows = conn.execute("SELECT id, title, done FROM todos ORDER BY id").fetchall()
    return [{"id": r[0], "title": r[1], "done": r[2]} for r in rows]


@app.post("/todos", status_code=201, dependencies=[Depends(rate_limit)])
def add_todo(todo: TodoIn, conn=Depends(get_conn)):
    row = conn.execute("INSERT INTO todos (title) VALUES (%s) RETURNING id, title, done", (todo.title,)).fetchone()
    return {"id": row[0], "title": row[1], "done": row[2]}


@app.patch("/todos/{todo_id}")
def update_todo(todo_id: int, patch: TodoPatch, conn=Depends(get_conn)):
    row = conn.execute("UPDATE todos SET done = %s WHERE id = %s RETURNING id, title, done", (patch.done, todo_id)).fetchone()
    if row is None:
        raise HTTPException(status_code=404, detail="Todo not found")
    return {"id": row[0], "title": row[1], "done": row[2]}


@app.delete("/todos/{todo_id}", status_code=204)
def delete_todo(todo_id: int, conn=Depends(get_conn)):
    if conn.execute("DELETE FROM todos WHERE id = %s", (todo_id,)).rowcount == 0:
        raise HTTPException(status_code=404, detail="Todo not found")
