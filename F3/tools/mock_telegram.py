"""A pretend Telegram API for practising alerts without internet.
Run:  python3 tools/mock_telegram.py      then set TELEGRAM_API_BASE=http://localhost:8081 in .env
Every message is printed and saved to logs/telegram_mock.log."""
import json
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

LOG = Path(__file__).resolve().parent.parent / "logs" / "telegram_mock.log"


class Handler(BaseHTTPRequestHandler):
    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        line = f"[mock Telegram → chat {body.get('chat_id')}] {body.get('text')}"
        print(line, flush=True)
        with open(LOG, "a", encoding="utf-8") as f:
            f.write(line + "\n")
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(b'{"ok": true, "result": {"message_id": 1}}')

    def log_message(self, *args):
        pass


if __name__ == "__main__":
    print("Mock Telegram listening on http://localhost:8081")
    HTTPServer(("localhost", 8081), Handler).serve_forever()
