"""M5.08: a safe webhook receiver for lead events.

    python -m webhooks.receiver                # verify -> reply 202 at once -> process in the background
    python -m webhooks.receiver --naive        # no dedupe, create-not-upsert (to watch duplicates happen)
    python -m webhooks.receiver --slow         # does the slow work BEFORE replying (to watch retries happen)

Endpoint: POST http://localhost:8030/webhooks/lead
Headers:  X-Lead-Timestamp, X-Lead-Signature (sha256=...), X-Event-Id
"""
import argparse, json, queue, threading, time, datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from common.env import load_env, need
load_env()
from webhooks.signing import verify_lead
from webhooks import handler

IST = datetime.timezone(datetime.timedelta(hours=5, minutes=30))
JOBS = queue.Queue()
MODE = {"naive": False, "slow": 0.0}
STORE = None


def log(msg):
    print(f"[{datetime.datetime.now(IST):%H:%M:%S}] {msg}", flush=True)


def worker():
    while True:
        ev = JOBS.get()
        try:
            handler.handle(ev, STORE, safe=not MODE["naive"], log=log)
        except Exception as e:
            log(f"  ERROR processing {ev.get('event_id')}: {e}")
        JOBS.task_done()


class H(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def answer(self, code, obj):
        data = json.dumps(obj).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_POST(self):
        t0 = time.time()
        raw = self.rfile.read(int(self.headers.get("Content-Length") or 0))
        ok, why = verify_lead(need("LEAD_WEBHOOK_SECRET"), raw, self.headers.get("X-Lead-Timestamp"), self.headers.get("X-Lead-Signature"))
        if not ok:
            log(f"401 rejected: {why}")
            return self.answer(401, {"error": why})
        ev = json.loads(raw)
        ev.setdefault("event_id", self.headers.get("X-Event-Id"))
        if MODE["slow"]:  # the mistake: do the work first, reply later
            time.sleep(MODE["slow"])
            handler.handle(ev, STORE, safe=not MODE["naive"], log=log)
            log(f"202 after {time.time() - t0:.1f}s (too late if the sender gave up at 3s)")
            return self.answer(202, {"accepted": ev["event_id"]})
        JOBS.put(ev)  # the fix: queue it, reply now
        log(f"202 {ev['event_id']} accepted in {1000 * (time.time() - t0):.0f} ms")
        self.answer(202, {"accepted": ev["event_id"]})


def serve(port=8030, naive=False, slow=0.0, store=None):
    global STORE
    MODE.update(naive=naive, slow=slow)
    STORE = store
    threading.Thread(target=worker, daemon=True).start()
    srv = ThreadingHTTPServer(("127.0.0.1", port), H)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--naive", action="store_true")
    ap.add_argument("--slow", type=float, default=0.0, help="seconds of work before replying")
    a = ap.parse_args()
    from idem.store import Store
    st = Store(); st.setup()
    serve(naive=a.naive, slow=a.slow, store=st)
    log("listening on http://localhost:8030/webhooks/lead" + (" (NAIVE)" if a.naive else "") + (f" (SLOW {a.slow}s)" if a.slow else ""))
    threading.Event().wait()
