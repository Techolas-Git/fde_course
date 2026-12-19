#!/usr/bin/env bash
# The rollback drill on real Azure Container Apps (M8.17). Practise it on YOUR lab resource group before launch day.
# VERIFY each command on a lab account first: the containerapp CLI changes often. Nothing here deletes anything.
#
#   export RG=hr-m8-<yourname> ACR=hrm8<yourname> APP=hr-assistant
#   bash ops/rollback_drill.sh status          # revisions and where traffic goes
#   bash ops/rollback_drill.sh multi           # once: switch to multiple-revision mode
#   bash ops/rollback_drill.sh stage v2        # deploy image tag v2 as a new revision at 0% traffic
#   bash ops/rollback_drill.sh smoke <rev>     # smoke-test one revision on its own URL
#   bash ops/rollback_drill.sh shift <rev>     # send 100% to that revision
#   bash ops/rollback_drill.sh rollback        # 100% back to the revision before the active one
#   bash ops/rollback_drill.sh flag-off smart_model    # the kill switch (flags kept as an env var here)
set -euo pipefail
: "${RG:?set RG}" "${APP:=hr-assistant}"
cmd="${1:-status}"

revisions() { az containerapp revision list -n "$APP" -g "$RG" \
  --query "sort_by([].{name:name, created:properties.createdTime, traffic:properties.trafficWeight, active:properties.active}, &created)" -o table; }

case "$cmd" in
  status)   revisions ;;
  multi)    az containerapp revision set-mode -n "$APP" -g "$RG" --mode multiple -o none && echo "multiple-revision mode on" ;;
  stage)    TAG="${2:?image tag}"; : "${ACR:?set ACR}"
            CUR=$(az containerapp show -n "$APP" -g "$RG" --query "properties.latestRevisionName" -o tsv)
            az containerapp update -n "$APP" -g "$RG" --image "$ACR.azurecr.io/hr-assistant:$TAG" \
              --revision-suffix "${TAG//./-}" -o none
            NEW=$(az containerapp show -n "$APP" -g "$RG" --query "properties.latestRevisionName" -o tsv)
            az containerapp ingress traffic set -n "$APP" -g "$RG" --revision-weight "$CUR=100" "$NEW=0" -o none
            echo "staged $NEW at 0% (users still on $CUR). Next: bash ops/rollback_drill.sh smoke $NEW" ;;
  smoke)    REV="${2:?revision name}"
            FQDN=$(az containerapp revision show -n "$APP" -g "$RG" --revision "$REV" --query properties.fqdn -o tsv)
            echo "smoke test https://$FQDN"
            curl -fsS "https://$FQDN/health" && echo
            curl -fsS "https://$FQDN/ready" && echo
            echo "Now ask the three smoke questions with a test user's key (RUNBOOK.md, 'Smoke test')." ;;
  shift)    REV="${2:?revision name}"
            az containerapp ingress traffic set -n "$APP" -g "$RG" --revision-weight "$REV=100" -o none
            echo "100% -> $REV"; revisions ;;
  rollback) PREV=$(az containerapp revision list -n "$APP" -g "$RG" \
              --query "sort_by([?properties.active], &properties.createdTime)[-2].name" -o tsv)
            echo "rolling back: 100% -> $PREV (time: $(date -u +%H:%MZ))"
            az containerapp ingress traffic set -n "$APP" -g "$RG" --revision-weight "$PREV=100" -o none
            revisions; echo "Now run the smoke test on the main URL and write the time in the incident note." ;;
  flag-off) FLAG="${2:?flag name}"
            echo "Flags in the course app live in ops/flags.json. In Azure, keep FLAGS_FILE on a mounted share, or"
            echo "use Azure App Configuration (VERIFY). Without either, an env var change makes a NEW revision:"
            echo "  az containerapp update -n $APP -g $RG --set-env-vars FLAG_${FLAG^^}=0   (slower: a restart)" ;;
  *)        echo "unknown command: $cmd"; exit 2 ;;
esac
