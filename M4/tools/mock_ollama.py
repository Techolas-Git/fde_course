"""A tiny stand-in for the Ollama server, for testing OUR plumbing with no model downloaded.

It answers on http://localhost:11434 with the same JSON shapes as Ollama's /api/tags and
/api/chat (stream and non-stream). The "model" just returns canned text: it is NOT a model.
Use it in tests and when the lab network blocks the 2.5 GB download. Then use the real thing.

    python3 tools/mock_ollama.py --port 11434
"""
import argparse
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

MODELS = ["qwen3:4b", "llama3.2:3b"]
CANNED = '{"intent": "order_status", "order_id": "NK-1042", "language": "en", "needs_human": false}'


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def _send(self, code, obj, ndjson=None):
        self.send_response(code)
        self.send_header("Content-Type", "application/x-ndjson" if ndjson else "application/json")
        self.end_headers()
        if ndjson:
            for ev in ndjson:
                self.wfile.write((json.dumps(ev) + "\n").encode())
        else:
            self.wfile.write(json.dumps(obj).encode())

    def do_GET(self):
        if self.path == "/api/tags":
            return self._send(200, {"models": [{"name": m, "size": 2_500_000_000} for m in MODELS]})
        self._send(404, {"error": "not found"})

    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        if body.get("model") not in MODELS:
            return self._send(404, {"error": f"model '{body.get('model')}' not found"})
        text = CANNED if body.get("format") else "Namaskaram! How can I help with your order?"
        if body.get("stream", True):
            words = text.split(" ")
            evs = [{"model": body["model"], "message": {"role": "assistant", "content": w + (" " if i < len(words) - 1 else "")},
                    "done": False} for i, w in enumerate(words)]
            evs.append({"model": body["model"], "message": {"role": "assistant", "content": ""}, "done": True,
                        "prompt_eval_count": 42, "eval_count": len(words)})
            return self._send(200, None, ndjson=evs)
        self._send(200, {"model": body["model"], "message": {"role": "assistant", "content": text}, "done": True,
                         "prompt_eval_count": 42, "eval_count": len(text.split())})


def serve(port=11434):
    srv = ThreadingHTTPServer(("127.0.0.1", port), Handler)
    return srv


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--port", type=int, default=11434)
    a = ap.parse_args()
    print(f"mock Ollama on http://127.0.0.1:{a.port} (NOT a real model)")
    serve(a.port).serve_forever()
