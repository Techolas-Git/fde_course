#!/usr/bin/env bash
# Runs once when the codespace is created. Installs what the laptop setup guide installs,
# so the course steps work the same here as on your Ubuntu/WSL laptop.
set -euo pipefail

sudo apt-get update -y
sudo DEBIAN_FRONTEND=noninteractive apt-get install -y \
  python3-venv python3-pip sqlite3 \
  postgresql postgresql-contrib postgresql-16-pgvector \
  tesseract-ocr tesseract-ocr-mal

# PostgreSQL: start it and give the codespace user a database role, like a local install.
sudo service postgresql start
sudo -u postgres createuser --superuser "$(whoami)" 2>/dev/null || true
createdb "$(whoami)" 2>/dev/null || true

# The notes expect the course code at ~/ai-engineer/<module>.
ln -sfn "$(pwd)" "$HOME/ai-engineer"

echo
echo "Ready. Course code: ~/ai-engineer (F1, F2, ... M10). PostgreSQL with pgvector is running; Docker works."
echo "Stop this codespace when you finish (GitHub > Codespaces > Stop) to save your free hours."
