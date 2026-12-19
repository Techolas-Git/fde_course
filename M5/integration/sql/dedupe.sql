-- M5.08 · idempotency tables (PostgreSQL). Run: psql "$DATABASE_URL" -f sql/dedupe.sql
-- 1. Every inbound event, keyed by the sender's event id (the idempotency key).
CREATE TABLE IF NOT EXISTS processed_events (
    event_id     TEXT PRIMARY KEY,                 -- the same id on every retry of the same event
    source       TEXT NOT NULL,                    -- web_form, telegram, slack_action ...
    received_at  TIMESTAMPTZ NOT NULL DEFAULT now(),
    status       TEXT NOT NULL DEFAULT 'processing', -- processing -> done / failed
    result       JSONB
);

-- 2. "Already alerted?" One Slack alert per lead per day.
CREATE TABLE IF NOT EXISTS lead_alerts (
    alert_key    TEXT PRIMARY KEY,                 -- phone|course|YYYY-MM-DD
    slack_ts     TEXT,                             -- the message id, so buttons can edit it later
    alerted_at   TIMESTAMPTZ NOT NULL DEFAULT now()
);

-- 3. Out-of-hours alerts wait here until 9 AM.
CREATE TABLE IF NOT EXISTS alert_queue (
    alert_key    TEXT PRIMARY KEY,
    payload      JSONB NOT NULL,
    due_at       TIMESTAMPTZ NOT NULL,
    sent_at      TIMESTAMPTZ
);
CREATE INDEX IF NOT EXISTS alert_queue_due ON alert_queue (due_at) WHERE sent_at IS NULL;
