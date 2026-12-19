#!/usr/bin/env bash
# Run every M9 demo and check offline. Stops on the first failure.
set -euo pipefail
cd "$(dirname "$0")"
echo "== partner cases"; python3 -m cases.run list
for s in banking healthcare retail logistics education realestate; do echo "-- $s baseline"; python3 -m cases.run $s baseline; done
python3 cases/check_cases.py
echo "== sample capstone"; python3 sample_capstone/evaluate.py; python3 sample_capstone/replay.py
python3 sample_capstone/redteam.py; python3 sample_capstone/cost_roi.py; python3 sample_capstone/user_testing.py
python3 sample_capstone/readout.py; python3 sample_capstone/handover_check.py; python3 sample_capstone/feedback.py
echo "== capstone starter (walking skeleton)"; for s in banking healthcare retail logistics education realestate; do CASE=$s python3 capstone_starter/check_skeleton.py | tail -1; done
echo "== exercises (TODO until you write them)"; python3 exercises/m9_01_02_starter.py; python3 exercises/m9_03_07_starter.py; python3 exercises/m9_08_12_starter.py; python3 exercises/m9_13_15_starter.py
echo "== tests"; python3 -m pytest -q tests capstone_starter/tests
echo "ALL OK"
