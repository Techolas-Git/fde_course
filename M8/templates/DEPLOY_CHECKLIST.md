# Deploy checklist (M8.02-M8.03). Tick only what you can SHOW.

- [ ] Budget + alerts set BEFORE the first deploy (screenshot)
- [ ] Image builds from a pinned base; runs as non-root; no secrets in the image (`docker history`, check_dockerfile.py 8/8)
- [ ] Registry: image pushed (or built with `az acr build`) with a version tag, not `latest`
- [ ] Secrets as Container Apps secrets (`secretref:`), never as plain env values or in Git
- [ ] Health endpoint answers; the platform's probe uses it
- [ ] Database / internal services NOT reachable from the internet (internal ingress or private network)
- [ ] Logs readable in Azure (`az containerapp logs show ... --follow`); no emails, questions or keys in them
- [ ] Region chosen on purpose (Central India for Indian users' data)
- [ ] "How to deploy" written in the runbook so someone else can repeat it
- [ ] Teardown tested (or written and ready): `deploy/azure/teardown.sh`
