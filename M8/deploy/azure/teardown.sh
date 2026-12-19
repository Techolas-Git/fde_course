#!/usr/bin/env bash
# Delete EVERYTHING in the resource group (registry, environment, apps). Costs stop. Not reversible.
set -euo pipefail
: "${RG:?set RG}"
read -r -p "Delete resource group $RG and everything in it? Type its name to confirm: " ok
[ "$ok" = "$RG" ] || { echo "cancelled"; exit 1; }
az group delete -n "$RG" --yes --no-wait
echo "Deleting $RG (takes a few minutes). Check: az group exists -n $RG"
