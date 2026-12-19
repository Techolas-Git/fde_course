"""A worker process: loop forever, take a job, run it. Run as many as you need (they share Redis).
    REDIS_URL=redis://localhost:6379/0 python3 -m jobs.worker
In Container Apps a worker is a second container app with no ingress, scaled on queue length (VERIFY KEDA
Redis scaler settings), or a Container Apps job."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import os
import time

from jobs import jobq  # noqa: E402
from jobs.ingest import FlakyEmbedder, make_handler
from jobs.store import RedisStore


def main():
    store = RedisStore(os.environ.get("REDIS_URL", "redis://localhost:6379/0"))
    handlers = {"ingest": make_handler(FlakyEmbedder(0))}
    while True:
        job_id, outcome = jobq.work_once(store, handlers)
        if job_id:
            print(job_id, outcome, flush=True)
        else:
            time.sleep(0.5)


if __name__ == "__main__":
    main()
