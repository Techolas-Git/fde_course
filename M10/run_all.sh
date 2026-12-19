#!/usr/bin/env bash
# M10 course files: run every check and the tests (offline, standard library + pytest).
set -e
cd "$(dirname "$0")"
echo "== resume";    python3 resume/resume_check.py
echo "== github";    python3 github/profile_check.py
echo "== portfolio"; python3 portfolio/case_check.py; python3 portfolio/build.py
echo "== take-home"; python3 takehome/make_data.py >/dev/null && echo "briefs A and B: data rebuilt from the fixed seed"
echo "== exercises"; python3 exercises/m10_01_02_starter.py; python3 exercises/m10_03_05_starter.py; python3 exercises/m10_06_08_starter.py; python3 exercises/m10_09_10_starter.py
echo "== debugging practice (each repo has ONE planted bug: failures expected)"
for r in debugging/delivery_slots debugging/refund_rules; do (cd "$r" && python3 -m pytest -q -p no:cacheprovider | tail -1) || true; done
echo "== tests";     python3 -m pytest -q -p no:cacheprovider tests
echo "ALL OK"
