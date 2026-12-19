#!/usr/bin/env bash
# Wake your free-tier backends 10 minutes before you present (they sleep after 15 idle minutes).
# Usage: ./wake_apps.sh https://career-anu.onrender.com https://todo-backend-anu.onrender.com
for url in "$@"; do
  code=$(curl -s -o /dev/null -w "%{http_code} in %{time_total}s" --max-time 90 "$url/health")
  echo "$url/health -> $code"
done
