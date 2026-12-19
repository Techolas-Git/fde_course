#!/usr/bin/env bash
# Called by cron. cron starts with almost no environment, so:
#   1. cd into the project (so .env, data/ and logs/ are found)
#   2. use the virtual environment's python by its full path
#   3. append everything to logs/cron.log, so a failed run is never silent
cd "$(dirname "$0")/.." || exit 1
PY="${PY:-.venv/bin/python}"
"$PY" -m etl_exercise.kayal_etl >> logs/cron.log 2>&1
status=$?
echo "$(date '+%F %T') kayal_etl finished, exit $status" >> logs/cron.log
exit $status
