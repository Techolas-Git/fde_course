"""The web side of the queue: upload → 202 Accepted with a job id → poll the job's status.
A request never waits for the slow work, so it can't time out (Container Apps ends HTTP requests after
about 4 minutes: VERIFY the current limit), and a burst of uploads just makes the queue longer.

    uvicorn jobs.api:app --port 8300        (REDIS_URL unset = in-memory store)
"""
import os

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from jobs import jobq
from jobs.store import MemoryStore, RedisStore

store = RedisStore(os.environ["REDIS_URL"]) if os.environ.get("REDIS_URL") else MemoryStore()
app = FastAPI(title="HR assistant: document ingestion jobs")


class Upload(BaseModel):
    file: str
    version: str


@app.post("/admin/ingest", status_code=202)
def ingest(u: Upload):
    job_id, new = jobq.enqueue(store, "ingest", {"file": u.file}, idem_key=f"{u.file}@{u.version}")
    return {"job_id": job_id, "new": new, "status_url": f"/jobs/{job_id}"}


@app.get("/jobs/{job_id}")
def job(job_id: str):
    s = jobq.status(store, job_id)
    if not s:
        raise HTTPException(404, "no such job")
    return s
