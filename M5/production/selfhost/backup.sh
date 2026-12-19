#!/usr/bin/env bash
# Nightly n8n backup: the PostgreSQL database + every workflow as JSON + the n8n_data volume. Keeps 14 days.
#   Docker server:  cd ~/n8n && MODE=docker ./backup.sh       (cron: 30 1 * * * cd ~/n8n && MODE=docker ./backup.sh)
#   Local practice: MODE=local PGHOST=/tmp/pg PGPORT=5433 PGUSER=postgres PGDATABASE=n8n ./backup.sh
# Then COPY the backup off the server (another machine or cloud storage): a backup on the same disk dies with the disk.
# The encryption key is NOT in here on purpose: it lives in the password manager. Without it, restored credentials are useless.
set -euo pipefail
BACKUP_DIR=${BACKUP_DIR:-/var/backups/n8n}
STAMP=$(date +%Y-%m-%d_%H%M)
DEST="$BACKUP_DIR/$STAMP"
mkdir -p "$DEST"
MODE=${MODE:-docker}

if [ "$MODE" = docker ]; then
  set -a; . ./.env; set +a
  docker compose exec -T postgres pg_dump -U "$POSTGRES_USER" -Fc "$POSTGRES_DB" > "$DEST/n8n_db.dump"
  docker compose exec -T -u node n8n n8n export:workflow --backup --output=/home/node/.n8n/backup/workflows/ > /dev/null
  docker compose cp n8n:/home/node/.n8n/backup/workflows "$DEST/workflows"
  docker run --rm -v "$(basename "$PWD")_n8n_data":/data -v "$DEST":/out alpine tar czf /out/n8n_data.tgz -C /data .
else
  pg_dump -Fc "${PGDATABASE:-n8n}" > "$DEST/n8n_db.dump"
fi

(cd "$DEST" && sha256sum ./* > SHA256SUMS)
find "$BACKUP_DIR" -mindepth 1 -maxdepth 1 -type d -mtime +14 -exec rm -rf {} +
echo "backup ok: $DEST ($(du -sh "$DEST" | cut -f1))"
