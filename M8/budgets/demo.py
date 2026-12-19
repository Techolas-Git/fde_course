"""M8.13 demo: a week of (course-made) traces, the budget check before and after a release, the fixes, the alert.

    python3 budgets/demo.py
"""
import json
import os
import subprocess
import sys
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TRACES = str(ROOT / "data" / "traces" / "hr_traces_sample.jsonl")
received = []


class Catcher(BaseHTTPRequestHandler):
    def do_POST(self):
        received.append(json.loads(self.rfile.read(int(self.headers["Content-Length"]))))
        self.send_response(200)
        self.end_headers()

    def log_message(self, *a):
        pass


def run(*args, env=None):
    p = subprocess.run([sys.executable, *args], cwd=ROOT, capture_output=True, text=True, env=env)
    return p.returncode, p.stdout.rstrip()


def main():
    print("== 1. Seven days of /ask traces (python3 tracing/dashboard.py data/traces/hr_traces_sample.jsonl)")
    print(run("tracing/dashboard.py", TRACES, "--route", "/ask")[1])
    print("\n== 2. Budgets before the 14 Dec release (--until 2026-12-13)")
    code, out = run("budgets/check_budgets.py", TRACES, "--until", "2026-12-13")
    print("\n".join(out.splitlines()[:6]) + f"\n   exit code {code}")
    print("\n== 3. Budgets after it (--since 2026-12-14)")
    code, out = run("budgets/check_budgets.py", TRACES, "--since", "2026-12-14")
    print(out.split("\nALERT")[0] + f"\n   exit code {code}")
    print("\n== 4. Which fix? (python3 budgets/whatif.py ... --since 2026-12-14)")
    print(run("budgets/whatif.py", TRACES, "--since", "2026-12-14")[1])
    print("\n== 5. The alert, sent to a webhook (a local stand-in for Slack here)")
    srv = HTTPServer(("127.0.0.1", 0), Catcher)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    env = {**os.environ, "ALERT_WEBHOOK": f"http://127.0.0.1:{srv.server_port}/hook"}
    code, out = run("budgets/check_budgets.py", TRACES, "--since", "2026-12-14", "--alert", env=env)
    print(out.splitlines()[-1])
    print(f"   the webhook received: {received[0]['text']}")
    srv.shutdown()


if __name__ == "__main__":
    main()
