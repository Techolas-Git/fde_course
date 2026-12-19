"""A small job queue on Redis (M8.04): what RQ, Celery or Arq do for you, in about 100 lines.

    enqueue()   the web request adds a job and returns at once (HTTP 202 + a job id)
    work_once() a worker takes one job and runs it
    status()    the user (or the app) asks how the job is doing

Failures:
    TransientError    retry later, waiting longer each time (1 s, 2 s, 4 s ... capped)
    any other error   the job is broken (a 'poison' job): retrying won't help, so it goes straight to 'dead'
    too many retries  also 'dead'. Dead jobs wait in the dead-letter list for a person to look at.
Idempotency: enqueue with a key (e.g. the document's id + version). The same key within a day returns the
SAME job id instead of a second job, so a double click or a retried upload doesn't ingest twice (M5.08 again).
"""
import json
import time
import uuid

READY, DELAYED, DEAD = "jobs:ready", "jobs:delayed", "jobs:dead"


class TransientError(Exception):
    """The service was busy or down: worth trying again later."""


def backoff(attempt, base=1.0, cap=60.0):
    """Wait before retry number `attempt` (1, 2, 3 ...): base, 2*base, 4*base ... never more than cap."""
    return min(cap, base * 2 ** (attempt - 1))


def enqueue(store, kind, payload, idem_key=None, now=None):
    now = time.time() if now is None else now
    job_id = "j_" + uuid.uuid4().hex[:8]
    if idem_key:
        if not store.set_nx(f"jobs:idem:{idem_key}", job_id, ttl=86400):
            return store.get(f"jobs:idem:{idem_key}"), False          # already queued or done: same job
    store.hset(f"jobs:{job_id}", {"kind": kind, "payload": json.dumps(payload), "status": "queued",
                                   "attempts": 0, "created": round(now, 3)})
    store.lpush(READY, job_id)
    return job_id, True


def status(store, job_id):
    h = store.hgetall(f"jobs:{job_id}")
    return {k: h[k] for k in ("kind", "status", "attempts", "result", "error") if k in h} if h else None


def work_once(store, handlers, now=None, max_attempts=3, base=1.0):
    """Run at most one job. Returns (job_id, outcome) or (None, 'idle')."""
    now = time.time() if now is None else now
    for job_id in store.zpop_due(DELAYED, now):                     # retries whose wait is over
        store.lpush(READY, job_id)
    job_id = store.rpop(READY)
    if not job_id:
        return None, "idle"
    key = f"jobs:{job_id}"
    job = store.hgetall(key)
    attempts = int(job["attempts"]) + 1
    store.hset(key, {"status": "running", "attempts": attempts})
    try:
        result = handlers[job["kind"]](json.loads(job["payload"]))
    except TransientError as e:
        if attempts >= max_attempts:
            store.hset(key, {"status": "dead", "error": f"gave up after {attempts} tries: {e}"})
            store.lpush(DEAD, job_id)
            return job_id, "dead"
        wait = backoff(attempts, base)
        store.hset(key, {"status": "retrying", "error": str(e)})
        store.zadd(DELAYED, now + wait, job_id)
        return job_id, f"retry in {wait:g}s"
    except Exception as e:                                         # a poison job: don't retry
        store.hset(key, {"status": "dead", "error": f"{type(e).__name__}: {e}"})
        store.lpush(DEAD, job_id)
        return job_id, "dead"
    store.hset(key, {"status": "done", "result": json.dumps(result), "error": ""})
    return job_id, "done"


def counts(store):
    return {"ready": store.llen(READY), "delayed": store.zcard(DELAYED), "dead": store.llen(DEAD)}
