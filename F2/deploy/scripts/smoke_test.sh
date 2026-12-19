#!/usr/bin/env bash
# Smoke test a deployed backend: ./smoke_test.sh https://todo-backend-anu.onrender.com
set -eu
URL="${1:?usage: ./smoke_test.sh <backend-url>}"
echo "health:";  curl -sS --max-time 90 "$URL/health"; echo
echo "add:";     curl -sS -X POST "$URL/todos" -H "Content-Type: application/json" -d '{"title":"Smoke test"}'; echo
echo "list:";    curl -sS "$URL/todos"; echo
