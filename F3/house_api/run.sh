#!/usr/bin/env bash
# Start the API on http://127.0.0.1:8000 (interactive docs at /docs)
cd "$(dirname "$0")" && uvicorn app:app --reload
