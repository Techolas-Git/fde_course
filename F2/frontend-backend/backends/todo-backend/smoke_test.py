"""Smoke test for the to-do backend. Start the server first (./run.sh), then in a second terminal:
    python3 smoke_test.py
Uses only Python's standard library."""
import json
import urllib.request
from urllib.error import HTTPError

BASE = "http://localhost:8000"


def call(method, path, body=None, headers=None):
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(BASE + path, data=data, method=method,
                                 headers={"Content-Type": "application/json", **(headers or {})})
    try:
        with urllib.request.urlopen(req) as res:
            text = res.read().decode()
            return res.status, (json.loads(text) if text else None), dict(res.headers)
    except HTTPError as e:
        text = e.read().decode()
        try:
            body = json.loads(text) if text else None
        except json.JSONDecodeError:
            body = text  # some errors (like a refused CORS preflight) are plain text
        return e.code, body, dict(e.headers)


print("GET /todos           ->", call("GET", "/todos")[:2])
status, todo, _ = call("POST", "/todos", {"title": "Call Amma"})
print("POST /todos          ->", status, todo)
print("PUT /todos/{id}      ->", call("PUT", f"/todos/{todo['id']}", {"title": "Call Amma", "done": True})[:2])
print("DELETE /todos/{id}   ->", call("DELETE", f"/todos/{todo['id']}")[:2])
print("DELETE again         ->", call("DELETE", f"/todos/{todo['id']}")[:2])
print("POST empty title     ->", call("POST", "/todos", {"title": "  "})[:2])
# CORS preflight: what the browser asks before a POST from the React app on port 5173
status, body, headers = call("OPTIONS", "/todos", headers={"Origin": "http://localhost:5173",
                                                            "Access-Control-Request-Method": "POST"})
print("CORS preflight 5173  ->", status, body or "", "| allow-origin:", headers.get("access-control-allow-origin"))
