#!/usr/bin/env bash
# Send one enquiry to a webhook with curl (F2.12 skills). Usage: ./send_enquiry.sh <url>
URL="${1:-http://localhost:5678/webhook-test/enquiry}"
curl -s -X POST "$URL" \
  -H "Content-Type: application/json" \
  -d '{"name":"Anu Joseph","phone":"98470 12345","email":"anu.joseph@example.in","course":"Data Analytics","message":"Weekend batch timings?","language":"en"}'
echo
