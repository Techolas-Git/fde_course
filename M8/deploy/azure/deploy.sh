#!/usr/bin/env bash
# Deploy the HR assistant to Azure Container Apps (M8.02). Run from the M8 folder after `az login`.
# VERIFY each command on a lab account before class (Azure CLI and the containerapp extension change often).
#
#   export RG=hr-m8-<yourname> ACR=hrm8<yourname> LOCATION=centralindia
#   export MODEL_API_KEY=... API_KEY_PEPPER=...        # from your password manager, never typed into a file
#   bash deploy/azure/deploy.sh
set -euo pipefail
: "${RG:?set RG}" "${ACR:?set ACR (lowercase letters and digits)}" "${MODEL_API_KEY:?}" "${API_KEY_PEPPER:?}"
LOCATION="${LOCATION:-centralindia}"   # Pune. Indian data stays in India; check the service is offered there.
ENV_NAME="${ENV_NAME:-hr-env}"; TAG="${TAG:-v1}"

echo "0. A budget alert FIRST: deploy/azure/budget.sh (or Cost Management > Budgets in the portal)"
az group create -n "$RG" -l "$LOCATION" -o none
echo "1. A private registry for your images (Basic tier)"
az acr create -n "$ACR" -g "$RG" --sku Basic -o none
echo "2. Build the image IN Azure from this folder (no local Docker needed; .dockerignore still applies)"
az acr build -r "$ACR" -t "hr-assistant:$TAG" . -o none
echo "3. The Container Apps environment (one per project: apps inside it share a private network)"
az containerapp extension add --name containerapp --upgrade -o none 2>/dev/null || true
az containerapp env create -n "$ENV_NAME" -g "$RG" -l "$LOCATION" -o none
echo "4. The course model server: INTERNAL ingress = reachable only from apps in this environment (M8.06)"
az containerapp create -n hr-model -g "$RG" --environment "$ENV_NAME" \
  --image "$ACR.azurecr.io/hr-assistant:$TAG" --registry-server "$ACR.azurecr.io" --registry-identity system \
  --command python --args "-m" "uvicorn" "gateway.course_model_server:app" "--host" "0.0.0.0" "--port" "8100" \
  --target-port 8100 --ingress internal --min-replicas 0 --max-replicas 1 --cpu 0.25 --memory 0.5Gi \
  --secrets model-key="$MODEL_API_KEY" --env-vars COURSE_MODEL_KEY=secretref:model-key -o none
MODEL_FQDN=$(az containerapp show -n hr-model -g "$RG" --query properties.configuration.ingress.fqdn -o tsv)
echo "5. The app: EXTERNAL ingress (HTTPS), secrets as Container Apps secrets, never as plain env values"
az containerapp create -n hr-assistant -g "$RG" --environment "$ENV_NAME" \
  --image "$ACR.azurecr.io/hr-assistant:$TAG" --registry-server "$ACR.azurecr.io" --registry-identity system \
  --target-port 8000 --ingress external --min-replicas 0 --max-replicas 2 --cpu 0.5 --memory 1.0Gi \
  --secrets model-key="$MODEL_API_KEY" pepper="$API_KEY_PEPPER" \
  --env-vars APP_ENV=prod AUTH_MODE=apikey MODEL_BASE_URL="https://$MODEL_FQDN/v1" \
             MODEL_API_KEY=secretref:model-key API_KEY_PEPPER=secretref:pepper -o none
URL=$(az containerapp show -n hr-assistant -g "$RG" --query properties.configuration.ingress.fqdn -o tsv)
echo "Live: https://$URL/health   (logs: az containerapp logs show -n hr-assistant -g $RG --follow)"
echo "Tear down when done: bash deploy/azure/teardown.sh"
