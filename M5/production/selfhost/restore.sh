#!/usr/bin/env bash
# Restore an n8n database dump made by backup.sh.  Usage: ./restore.sh /var/backups/n8n/2026-12-03_0130
#   Docker server:  MODE=docker ./restore.sh <backup folder>   (stops n8n first, starts it after)
#   Local practice: MODE=local PGHOST=/tmp/pg PGPORT=5433 PGUSER=postgres PGDATABASE=n8n ./restore.sh <folder>
# Before you start n8n again, put the SAME N8N_ENCRYPTION_KEY in .env (from the password manager).
set -euo pipefail
SRC=${1:?usage: restore.sh <backup folder>}
(cd "$SRC" && sha256sum -c --quiet SHA256SUMS) && echo "checksums ok"
MODE=${MODE:-docker}

if [ "$MODE" = docker ]; then
  set -a; . ./.env; set +a
  docker compose stop n8n
  docker compose exec -T postgres dropdb -U "$POSTGRES_USER" --if-exists "$POSTGRES_DB"
  docker compose exec -T postgres createdb -U "$POSTGRES_USER" "$POSTGRES_DB"
  docker compose exec -T postgres pg_restore -U "$POSTGRES_USER" -d "$POSTGRES_DB" --no-owner < "$SRC/n8n_db.dump"
  docker compose start n8n
else
  DB=${PGDATABASE:-n8n}
  dropdb --if-exists "$DB"
  createdb "$DB"
  pg_restore -d "$DB" --no-owner "$SRC/n8n_db.dump"
fi
echo "restore ok from $SRC"
