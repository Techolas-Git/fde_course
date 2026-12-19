#!/usr/bin/env bash
# Every M8 demo, offline. Docker and Azure steps are not run here (see the README).
set -u
export HR_APP_NO_AUTOLOAD=1
echo "== M8.01 the HR assistant as a service (in-process, dev mode)"
python3 - <<'PY'
from fastapi.testclient import TestClient
from hr_assistant import config
from hr_assistant.app import create_app
c = TestClient(create_app(config.load({})))
for u, q in [("anu", "How many casual leave days do I get in a year?"), ("anu", "What is the salary band for L3?"),
             ("rahul", "What is the salary band for L3?"), ("anu", "Is there a gym membership benefit?")]:
    r = c.post("/ask", json={"question": q}, headers={"x-dev-user": f"{u}@nilaveli.example"})
    print(f"{u:<6}{q:<50}-> {r.json()['answer']}")
PY
echo "== M8.01 E1 Dockerfile checker: the course Dockerfile, then the bad one"
python3 exercises/dockerfile_fix/check_dockerfile.py Dockerfile | tail -1
python3 exercises/dockerfile_fix/check_dockerfile.py exercises/dockerfile_fix/Dockerfile.bad | tail -1
echo "== M8.02 cost per month"
python3 deploy/cost_estimate.py
echo "== M8.06 prod refuses course defaults"
APP_ENV=prod python3 -c "from hr_assistant import config; config.load()" 2>&1 | tail -1
echo "== M8.06 secrets: files vs history"
D=$(mktemp -d); python3 security/make_leaky_repo.py "$D" >/dev/null
python3 security/secret_scan.py "$D" | tail -1; python3 security/secret_scan.py "$D" --history | tail -2
python3 security/secret_scan.py . | tail -1
python3 security/rotate.py
echo "== M8.05 sign-in, step by step"
python3 auth/demo_login.py 2>&1 | grep -v '^{"event\|HTTP Request'
echo "== M8.05 rate limits and the daily cap"
python3 ratelimit/demo.py
echo "== M8.04 the ingestion queue (in memory; add --redis URL for a real Redis)"
python3 jobs/demo.py
echo "== M8.07 what the Terraform and Kubernetes files would create"
python3 iac/read_tf.py iac
python3 iac/read_tf.py --state iac/state_example.json
python3 k8s/read_k8s.py k8s
echo "== M8.08 the gateway: cache, fallback, cooldown, budgets (starts two local course model servers)"
python3 gateway/demo_fallback.py
rm -f gateway/spend.jsonl
echo "== M8.09 prompt registry: eval gate, promotion, rollback"
python3 prompts/demo.py 2>&1 | grep -v "HTTP Request"
echo "== M8.10 cost per customer and ROI"
python3 costs/cost_model.py
echo "== M8.11 evals in CI: the judge check, one eval run, then two pull requests through the real workflow file"
python3 evals/judge_check.py
python3 evals/run_ci.py 2>&1 | grep -v "HTTP Request"
python3 evals/demo_pr.py
echo "== M8.21 self-check of a repo (here: this one)"
python3 evals/check_ci_mini.py .
echo "== M8.12 tracing: complaint -> trace -> eval case"
python3 tracing/demo.py 2>&1 | grep -v 'HTTP Request\|^{"event'
echo "== M8.13 latency and cost budgets (course-made traces)"
python3 budgets/demo.py
echo "== M8.24 the practice repo (slow on purpose)"
(cd practice/leave_bot && python3 load.py --n 10 2>&1 | grep -v "request from\|HTTP Request")
echo "== M8.14 guardrails: input, indirect injection, red-team basic, false blocks, the CI pull request"
python3 guardrails/demo.py 2>&1 | grep -v "HTTP Request"
echo "== M8.15 personal data"
python3 pii/demo.py
echo "== M8.16 red team: 50 attacks, guardrails off / on / on + fix"
python3 redteam/demo.py 2>&1 | grep -v "HTTP Request"
echo "== M8.17 rollback drill (offline)"
python3 ops/drill.py 2>&1 | grep -v "HTTP Request"
echo "== M8.18 go/no-go: the blank templates (NO-GO), then the worked example (GO)"
python3 launch/check_launch.py 2>&1 | grep -v "HTTP Request"
python3 launch/check_launch.py --docs launch/example 2>&1 | grep -v "HTTP Request"
echo "== M8.19 the first hour after launch, then M8.26 the error morning (course-made launch week)"
python3 launch/first_hour.py
python3 launch/first_hour.py --from 2027-01-13T09:50 --minutes 40
echo "== M8.26 triage of user reports"
python3 launch/triage.py
echo "== M8.20 the adoption report's numbers"
python3 launch/usage_report.py
echo "== exercises (starter: TODO) and tests"
python3 exercises/m8_01_06_starter.py
python3 exercises/m8_04_10_starter.py
python3 exercises/m8_11_24_starter.py
python3 exercises/m8_14_18_starter.py
python3 exercises/m8_19_20_starter.py
python3 -m pytest -q -p no:cacheprovider tests
