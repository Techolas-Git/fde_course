#!/usr/bin/env bash
# A monthly budget with alerts BEFORE the first deploy (M8.02). VERIFY: the CLI command and its flags.
# The portal way is the reliable one: Cost Management > Budgets > Add, amount in your currency,
# alerts at 50%, 80% and 100% to your email.
set -euo pipefail
: "${RG:?set RG}"; AMOUNT="${AMOUNT:-500}"     # in the subscription's billing currency
az consumption budget create --budget-name "${RG}-budget" --resource-group "$RG" \
  --amount "$AMOUNT" --category cost --time-grain monthly \
  --start-date "$(date +%Y-%m-01)" --end-date "$(date -d '+1 year' +%Y-%m-01)"
echo "Budget created. Add the email alerts in the portal (Cost Management > Budgets > ${RG}-budget > Alerts)."
