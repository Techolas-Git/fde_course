"""A tiny stand-in for n8n's two webhook URLs, so you can practise with curl without n8n.

  Test URL       http://localhost:5678/webhook-test/<path>  works only after you "listen" (one call, 120 s)
  Production URL http://localhost:5678/webhook/<path>       works only after you "publish"

Control it like the n8n editor does:
  curl -X POST localhost:5678/__listen/enquiry      (like clicking "Listen for test event")
  curl -X POST localhost:5678/__publish/enquiry     (like publishing the workflow)
This is a teaching mock. Real n8n's messages are similar but not identical.
Run: python3 mock_n8n.py
"""
import json, time, uuid
from http.server import BaseHTTPRequestHandler, HTTPServer

LISTENING = {}   # path -> time the test listener expires
PUBLISHED = set()
LOG = "received.jsonl"


class Handler(BaseHTTPRequestHandler):
    def _send(self, code, body):
        data = json.dumps(body, ensure_ascii=False).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def log_message(self, *args):  # keep the terminal quiet
        pass

    def do_POST(self):
        parts = self.path.strip("/").split("/", 1)
        if len(parts) != 2:
            return self._send(404, {"message": "Not found"})
        kind, path = parts
        if kind == "__listen":
            LISTENING[path] = time.time() + 120
            return self._send(200, {"listening": path, "for_seconds": 120})
        if kind == "__publish":
            PUBLISHED.add(path)
            return self._send(200, {"published": path})
        length = int(self.headers.get("Content-Length", 0))
        raw = self.rfile.read(length).decode("utf-8", "replace")
        if kind == "webhook-test":
            if LISTENING.get(path, 0) < time.time():
                return self._send(404, {"code": 404, "message": f'The requested webhook "POST {path}" is not registered.',
                                        "hint": "Click 'Listen for test event' in the editor, then try again. In test mode the webhook works for one call."})
            LISTENING.pop(path)  # one call only
        elif kind == "webhook":
            if path not in PUBLISHED:
                return self._send(404, {"code": 404, "message": f'The requested webhook "POST {path}" is not registered.',
                                        "hint": "The workflow must be published for its production URL to work."})
        else:
            return self._send(404, {"message": "Not found"})
        try:
            body = json.loads(raw)
        except json.JSONDecodeError:
            return self._send(400, {"error": "Body is not valid JSON"})
        rec = {"execution_id": uuid.uuid4().hex[:8], "url": kind, "body": body}
        with open(LOG, "a", encoding="utf-8") as f:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")
        return self._send(200, {"status": "received", "execution_id": rec["execution_id"], "mode": "test" if kind == "webhook-test" else "production"})


if __name__ == "__main__":
    print("Mock n8n webhooks on http://localhost:5678  (Ctrl+C to stop)")
    HTTPServer(("127.0.0.1", 5678), Handler).serve_forever()
