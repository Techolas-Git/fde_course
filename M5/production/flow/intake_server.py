"""The webhook front door for the Python lead flow (stands in for the n8n Webhook node).

    python3 flow/intake_server.py            # http://127.0.0.1:8022/webhook/enquiry

From M5.08: check the HMAC signature, reply fast (202 in milliseconds), do the slow work after (a queue + 4 workers).
GET /stats shows how many enquiries ended done / repeat / spam / held / duplicate, and the queue length.
POST /rerun-held re-runs everything in the holding place (use it after you fix the cause).
"""
import hashlib
import hmac
import json
import os
import queue
import sys
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

ThreadingHTTPServer.request_queue_size = 256  # the default (5) resets connections in a burst: a lost lead at the front door

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from flow.lead_flow import LeadFlow  # noqa: E402

PORT = int(os.environ.get("INTAKE_PORT", "8022"))
SECRET = os.environ.get("WEBHOOK_SECRET", "course-webhook-secret").encode()
Q = queue.Queue()
RESULTS = []
FLOW = None


def worker():
    while True:
        enq = Q.get()
        try:
            RESULTS.append(FLOW.process(enq))
        except Exception as err:  # noqa: BLE001 - a bug must never kill the worker
            RESULTS.append({"key": enq.get("id"), "status": "error", "error": str(err)})
        finally:
            Q.task_done()


class H(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def _send(self, code, obj):
        body = json.dumps(obj, ensure_ascii=False).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path == "/healthz":  # same answer as n8n's own health check
            return self._send(200, {"status": "ok"})
        if self.path == "/stats":
            counts = {}
            for r in RESULTS:
                counts[r["status"]] = counts.get(r["status"], 0) + 1
            return self._send(200, {"queue": Q.unfinished_tasks, "results": counts, "flow": FLOW.summary(), "stats": FLOW.stats,
                                    "alerts_sent": FLOW.alerter.sent})
        self._send(404, {})

    def do_POST(self):
        raw = self.rfile.read(int(self.headers.get("Content-Length") or 0))
        if self.path == "/rerun-held":
            out = FLOW.rerun_held()
            return self._send(200, {"rerun": len(out), "results": [r["status"] for r in out]})
        if self.path != "/webhook/enquiry":
            return self._send(404, {})
        sig = self.headers.get("X-Signature", "")
        good = "sha256=" + hmac.new(SECRET, raw, hashlib.sha256).hexdigest()
        if not hmac.compare_digest(sig, good):
            return self._send(401, {"error": "bad signature"})
        Q.put(json.loads(raw))
        self._send(202, {"accepted": True})


def main():
    global FLOW
    db = os.environ.get("FLOW_DB", "/tmp/lead_flow.db")
    if os.environ.get("FRESH", "1") == "1" and os.path.exists(db):
        os.remove(db)
    FLOW = LeadFlow(db, log=lambda *a: None)
    for _ in range(4):
        threading.Thread(target=worker, daemon=True).start()
    print(f"intake on http://127.0.0.1:{PORT}/webhook/enquiry", flush=True)
    ThreadingHTTPServer(("127.0.0.1", PORT), H).serve_forever()


if __name__ == "__main__":
    main()
