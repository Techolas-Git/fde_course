#!/usr/bin/env bash
# Smoke test after moving to the self-hosted n8n (or after an upgrade). Every line must say PASS.
#   N8N_URL=https://n8n.example.in WEBHOOK_SECRET=... ./smoke_test.sh
set -uo pipefail
N8N_URL=${N8N_URL:-https://n8n.example.in}
SECRET=${WEBHOOK_SECRET:?set WEBHOOK_SECRET (from the password manager, not from chat)}
pass() { echo "PASS  $1"; }
fail() { echo "FAIL  $1"; FAILED=1; }
FAILED=0

# 1. n8n is up (n8n answers /healthz with {"status":"ok"})
curl -fsS "$N8N_URL/healthz" | grep -q '"ok"' && pass "n8n /healthz answers ok" || fail "n8n /healthz"

# 2. plain HTTP is redirected to HTTPS
code=$(curl -s -o /dev/null -w '%{http_code}' "${N8N_URL/https:/http:}/healthz")
[ "$code" = 301 ] && pass "http redirects to https (301)" || fail "http gave $code, expected 301"

# 3. the editor is NOT open to the internet (run this from outside the office/VPN: expect 403)
code=$(curl -s -o /dev/null -w '%{http_code}' "$N8N_URL/signin")
[ "$code" = 403 ] && pass "editor blocked from outside (403)" || echo "INFO  editor returned $code (PASS only if you are inside the office/VPN)"

# 4. the PRODUCTION webhook accepts a correctly signed test enquiry
BODY='{"id":"SMOKE-'$(date +%s)'","channel":"form","name":"Smoke Test","phone":"+919400000001","email":"smoke@example.in","text":"smoke test, please ignore","received_at":"2026-12-03T11:00:00+05:30"}'
SIG="sha256=$(printf '%s' "$BODY" | openssl dgst -sha256 -hmac "$SECRET" | sed 's/^.* //')"
code=$(curl -s -o /dev/null -w '%{http_code}' -X POST "$N8N_URL/webhook/enquiry" -H 'Content-Type: application/json' -H "X-Signature: $SIG" -d "$BODY")
case $code in 200|202) pass "production webhook accepted a signed enquiry ($code)";; *) fail "production webhook gave $code";; esac

# 5. a bad signature is rejected
code=$(curl -s -o /dev/null -w '%{http_code}' -X POST "$N8N_URL/webhook/enquiry" -H 'Content-Type: application/json' -H "X-Signature: sha256=bad" -d "$BODY")
[ "$code" = 401 ] && pass "bad signature rejected (401)" || fail "bad signature gave $code, expected 401"

# 6. the TEST url is not public
code=$(curl -s -o /dev/null -w '%{http_code}' -X POST "$N8N_URL/webhook-test/enquiry" -d '{}')
[ "$code" = 403 ] && pass "webhook-test blocked from outside (403)" || echo "INFO  webhook-test returned $code"

[ $FAILED = 0 ] && echo "SMOKE TEST PASSED. Now delete the smoke-test lead from the CRM sandbox." || { echo "SMOKE TEST FAILED"; exit 1; }
