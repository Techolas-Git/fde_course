"""Smoke test for the recipe backend. Start the server first (./run.sh), then:  python3 smoke_test.py"""
import json
import urllib.request
from urllib.error import HTTPError

BASE = "http://localhost:8001"


def call(method, path, body=None):
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(BASE + path, data=data, method=method, headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req) as res:
            return res.status, json.loads(res.read().decode())
    except HTTPError as e:
        return e.code, json.loads(e.read().decode())


status, recipes = call("GET", "/recipes")
print("GET /recipes ->", status, len(recipes), "recipes")
status, plan = call("POST", "/plan", {"ingredients": ["coconut", "onion", "tomato"], "diet": "veg"})
print("POST /plan   ->", status)
for d in plan["days"]:
    print(f"  {d['day']}: {d['recipe']['name']:<22} uses {', '.join(d['uses']) or '-'}")
print("Bad diet     ->", call("POST", "/plan", {"ingredients": ["egg"], "diet": "keto"}))
