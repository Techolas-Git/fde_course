"""Ex 11 · Reply fast and process after.
This receiver does 4 seconds of "work" BEFORE it replies. A sender that waits 3 seconds gives up and retries.
    python -m exercises.ex11_fast_ack
    python -m webhooks.replay data/event_anjali.json --sender --url http://localhost:8040/hook
Fix it so the sender sees a 202 in well under a second and the work still happens exactly once."""
import json, time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

PROCESSED = []


def slow_work(ev):
    time.sleep(4)  # CRM + Slack + LLM, pretend
    PROCESSED.append(ev["event_id"])
    print("processed", ev["event_id"], "| total processed:", len(PROCESSED), flush=True)


class H(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def do_POST(self):
        ev = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        slow_work(ev)                       # TODO: move this off the request (queue/thread) ...
        self.send_response(202)             # ... and reply first
        self.end_headers()


if __name__ == "__main__":
    ThreadingHTTPServer(("127.0.0.1", 8040), H).serve_forever()
