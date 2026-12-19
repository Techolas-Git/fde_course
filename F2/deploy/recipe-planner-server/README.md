# Recipe planner: live deploy files (F2.12 trainer demo)
- `recipes.conf`: nginx site (reverse proxy: `/api/` -> FastAPI on 127.0.0.1:8000, everything else -> React build)
- `recipes-api.service`: systemd unit that keeps the backend running
- `deploy.sh`: the five steps, in order (DNS -> backend -> frontend -> nginx -> HTTPS)

These need a Linux server with nginx, certbot, a public IP and ports 80/443 open, plus a domain you control.
See the Trainer Notes, "Lab server deploy guide".
