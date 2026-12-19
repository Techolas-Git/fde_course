-- M5.08 · watch ON CONFLICT DO NOTHING RETURNING decide "first time or repeat?"
SET client_min_messages = warning;
DROP TABLE IF EXISTS demo_events;
CREATE TABLE demo_events (event_id TEXT PRIMARY KEY, received_at TIMESTAMPTZ DEFAULT now());
-- first delivery: a row comes back -> do the work
INSERT INTO demo_events (event_id) VALUES ('evt_form_0001') ON CONFLICT (event_id) DO NOTHING RETURNING event_id;
-- retry of the same event: no row comes back -> skip
INSERT INTO demo_events (event_id) VALUES ('evt_form_0001') ON CONFLICT (event_id) DO NOTHING RETURNING event_id;
SELECT count(*) AS rows_in_table FROM demo_events;
DROP TABLE demo_events;
