#!/usr/bin/env bash
# Backup + restore + encryption-key drill on a LOCAL PostgreSQL (no Docker, no n8n needed).
# It builds a tiny stand-in for n8n's database, encrypts one "credential" with an encryption key,
# backs up, deletes the database (the disaster), restores, then tries to read the credential
# with the RIGHT key and with a WRONG key.
#   PGHOST=/tmp/pg PGPORT=5433 PGUSER=postgres ./selfhost/drill/backup_restore_drill.sh
set -euo pipefail
cd "$(dirname "$0")/.."
export PGDATABASE=n8n_drill BACKUP_DIR=${BACKUP_DIR:-/tmp/n8n_backups}
KEY_RIGHT="drill-key-$(openssl rand -hex 8)"
KEY_WRONG="a-new-key-someone-generated-later"

echo "1. create the stand-in n8n database"
dropdb --if-exists n8n_drill; createdb n8n_drill
psql -q -v ON_ERROR_STOP=1 <<'SQL'
CREATE TABLE workflow_entity (id text PRIMARY KEY, name text, active boolean);
CREATE TABLE credentials_entity (id text PRIMARY KEY, name text, type text, data text);
INSERT INTO workflow_entity VALUES ('wf1','Lead intake',true),('wf2','Daily reconciliation',true),('wf3','Error alerts',true);
SQL
SECRET_JSON='{"accessToken":"pat-course-valid"}'
ENC=$(printf '%s' "$SECRET_JSON" | openssl enc -aes-256-cbc -pbkdf2 -a -A -pass "pass:$KEY_RIGHT")
psql -q -c "INSERT INTO credentials_entity VALUES ('c1','CRM sandbox','httpHeaderAuth','$ENC');"
psql -At -c "SELECT 'workflows: '||count(*) FROM workflow_entity;"
psql -At -c "SELECT 'credential as stored: '||left(data,32)||'...' FROM credentials_entity;"

echo "2. back up"
MODE=local ./backup.sh

echo "3. disaster: the database is gone"
dropdb n8n_drill
psql -At -d postgres -c "SELECT 'n8n_drill exists: '||count(*) FROM pg_database WHERE datname='n8n_drill';"

echo "4. restore from the newest backup"
LATEST=$(ls -d "$BACKUP_DIR"/*/ | sort | tail -1)
MODE=local ./restore.sh "$LATEST"
psql -At -c "SELECT 'workflows after restore: '||count(*) FROM workflow_entity;"

echo "5. read the credential back"
DATA=$(psql -At -c "SELECT data FROM credentials_entity WHERE id='c1';")
printf 'with the RIGHT key: '; printf '%s' "$DATA" | openssl enc -d -aes-256-cbc -pbkdf2 -a -A -pass "pass:$KEY_RIGHT"; echo
printf 'with a WRONG key:   '; printf '%s' "$DATA" | openssl enc -d -aes-256-cbc -pbkdf2 -a -A -pass "pass:$KEY_WRONG" 2>&1 | head -1 || true
echo "Lesson: the backup brought the workflows back, but credentials need the ORIGINAL key."
