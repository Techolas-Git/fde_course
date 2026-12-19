#!/usr/bin/env bash
# Trainer's F2.12 live deploy of the recipe planner. Run step by step, not all at once.
# Placeholders: recipes.example.in and 203.0.113.10 -> your real subdomain and lab-server IP.
set -eu
DOMAIN=recipes.example.in

echo "Step 1: DNS. In the domain's DNS panel add:  A  recipes  203.0.113.10  (TTL 300)"
echo "        Check it from your laptop:  dig +short $DOMAIN   (expect 203.0.113.10)"

echo "Step 2: backend"
cd ~/recipe-planner/backend
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
sudo cp ~/recipe-planner/deploy/recipes-api.service /etc/systemd/system/
sudo systemctl daemon-reload && sudo systemctl enable --now recipes-api
curl -s http://127.0.0.1:8000/health

echo "Step 3: frontend build"
cd ~/recipe-planner/frontend
VITE_API_URL=/api npm ci && VITE_API_URL=/api npm run build
sudo mkdir -p /var/www/recipes && sudo cp -r dist /var/www/recipes/

echo "Step 4: nginx"
sudo cp ~/recipe-planner/deploy/recipes.conf /etc/nginx/sites-available/
sudo ln -sf /etc/nginx/sites-available/recipes.conf /etc/nginx/sites-enabled/
sudo nginx -t && sudo systemctl reload nginx
curl -sI http://$DOMAIN | head -1

echo "Step 5: HTTPS with Let's Encrypt"
sudo certbot --nginx -d $DOMAIN --redirect -m trainer@example.in --agree-tos -n
curl -sI https://$DOMAIN | head -1
