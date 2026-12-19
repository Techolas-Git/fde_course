"""Idempotency helpers on PostgreSQL. The trick everywhere: INSERT ... ON CONFLICT DO NOTHING RETURNING.
If a row comes back, we are the first to see this key; if nothing comes back, someone already did the work."""
import json, os, pathlib
import psycopg

SQL = pathlib.Path(__file__).resolve().parents[1] / "sql" / "dedupe.sql"


class Store:
    def __init__(self, dsn=None):
        self.conn = psycopg.connect(dsn or os.environ.get("DATABASE_URL", "postgresql://postgres@localhost/fde_m5"), autocommit=True)

    def setup(self, reset=False):
        if reset:
            self.conn.execute("DROP TABLE IF EXISTS processed_events, lead_alerts, alert_queue")
        self.conn.execute(SQL.read_text())

    # 1. events
    def claim_event(self, event_id, source):
        row = self.conn.execute("INSERT INTO processed_events (event_id, source) VALUES (%s, %s) "
                                "ON CONFLICT (event_id) DO NOTHING RETURNING event_id", (event_id, source)).fetchone()
        return row is not None

    def finish_event(self, event_id, status, result):
        self.conn.execute("UPDATE processed_events SET status = %s, result = %s::jsonb WHERE event_id = %s",
                          (status, json.dumps(result, ensure_ascii=False), event_id))

    # 2. alerts
    def claim_alert(self, alert_key):
        row = self.conn.execute("INSERT INTO lead_alerts (alert_key) VALUES (%s) ON CONFLICT (alert_key) DO NOTHING "
                                "RETURNING alert_key", (alert_key,)).fetchone()
        return row is not None

    def save_alert_ts(self, alert_key, ts):
        self.conn.execute("UPDATE lead_alerts SET slack_ts = %s WHERE alert_key = %s", (ts, alert_key))

    def alert_ts(self, alert_key):
        row = self.conn.execute("SELECT slack_ts FROM lead_alerts WHERE alert_key = %s", (alert_key,)).fetchone()
        return row[0] if row else None

    def release_alert(self, alert_key):
        """Posting failed: give the key back so a retry can alert."""
        self.conn.execute("DELETE FROM lead_alerts WHERE alert_key = %s AND slack_ts IS NULL", (alert_key,))

    # 3. working-hours queue
    def queue_alert(self, alert_key, payload, due_at):
        row = self.conn.execute("INSERT INTO alert_queue (alert_key, payload, due_at) VALUES (%s, %s::jsonb, %s) "
                                "ON CONFLICT (alert_key) DO NOTHING RETURNING alert_key",
                                (alert_key, json.dumps(payload, ensure_ascii=False), due_at)).fetchone()
        return row is not None

    def due_alerts(self, now):
        rows = self.conn.execute("SELECT alert_key, payload::text FROM alert_queue WHERE sent_at IS NULL AND due_at <= %s "
                                 "ORDER BY due_at", (now,)).fetchall()
        return [(k, json.loads(p)) for k, p in rows]

    def mark_sent(self, alert_key):
        self.conn.execute("UPDATE alert_queue SET sent_at = now() WHERE alert_key = %s", (alert_key,))

    def counts(self):
        q = lambda t: self.conn.execute(f"SELECT count(*) FROM {t}").fetchone()[0]
        return {"events": q("processed_events"), "alerts": q("lead_alerts"), "queued": q("alert_queue WHERE sent_at IS NULL")}
