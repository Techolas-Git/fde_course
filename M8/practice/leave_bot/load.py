"""Send N questions to the bot and print how long they took (client side).

    python3 load.py                       # in-process (no server needed)
    python3 load.py --url http://localhost:8080 --n 40
"""
import argparse
import math
import random
import time


def pct(v, q):
    v = sorted(v)
    return v[max(0, math.ceil(q / 100 * len(v)) - 1)]


ap = argparse.ArgumentParser()
ap.add_argument("--url")
ap.add_argument("--n", type=int, default=30)
a = ap.parse_args()
if a.url:
    import httpx
    client = httpx.Client(base_url=a.url, timeout=10)
else:
    from fastapi.testclient import TestClient

    from app import app
    client = TestClient(app).__enter__()      # runs the app's start-up code, like uvicorn does
rng = random.Random(1)
qs = ["How many casual leaves do I have?", "Sick leave left?", "When is the next holiday?"]
ms = []
for _ in range(a.n):
    t0 = time.perf_counter()
    r = client.post("/ask", json={"employee_id": f"PP{1000 + rng.randint(1, 400)}", "question": rng.choice(qs)})
    ms.append((time.perf_counter() - t0) * 1000)
    assert r.status_code == 200, r.text
print(f"{a.n} requests: p50 {pct(ms, 50):.0f} ms, p95 {pct(ms, 95):.0f} ms, slowest {max(ms):.0f} ms")
