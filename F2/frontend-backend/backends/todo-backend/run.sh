#!/bin/bash
# One command to start the backend: ./run.sh
# First run: makes a virtual environment and installs FastAPI + uvicorn (needs internet once).
set -e
cd "$(dirname "$0")"
if [ ! -d .venv ]; then
  python3 -m venv .venv
  .venv/bin/pip install -q -r requirements.txt
fi
echo "Backend on http://localhost:8000   (docs: http://localhost:8000/docs)   Stop: Ctrl+C"
.venv/bin/uvicorn main:app --reload --port 8000
