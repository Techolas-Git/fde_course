-- EXAMPLE ONLY: a restaurant booking schema. Build YOURS from your signed-off scoping doc.
-- sudo -u postgres psql -f booking_assistant/example_schema.sql
DROP DATABASE IF EXISTS booking_demo;
DROP ROLE IF EXISTS booking_app;
CREATE ROLE booking_app LOGIN PASSWORD 'booking_pw_change_me';
CREATE DATABASE booking_demo;
\connect booking_demo
CREATE TABLE dining_tables (table_id INT PRIMARY KEY, seats INT NOT NULL CHECK (seats > 0));
CREATE TABLE bookings (
  booking_id   SERIAL PRIMARY KEY,
  table_id     INT  NOT NULL REFERENCES dining_tables,
  booking_date DATE NOT NULL,
  slot         TIME NOT NULL,                       -- 12:00, 13:30, 19:00, 20:30 ...
  party_size   INT  NOT NULL CHECK (party_size BETWEEN 1 AND 12),
  name         TEXT NOT NULL,
  phone        TEXT NOT NULL CHECK (phone ~ '^[6-9][0-9]{9}$'),
  status       TEXT NOT NULL DEFAULT 'confirmed',
  created_at   TIMESTAMP NOT NULL DEFAULT now(),
  UNIQUE (table_id, booking_date, slot)             -- the database itself refuses a double booking
);
INSERT INTO dining_tables VALUES (1,2),(2,2),(3,4),(4,4),(5,6),(6,8);
GRANT CONNECT ON DATABASE booking_demo TO booking_app;
GRANT USAGE ON SCHEMA public TO booking_app;
GRANT SELECT ON dining_tables TO booking_app;
GRANT SELECT, INSERT ON bookings TO booking_app;
GRANT USAGE ON SEQUENCE bookings_booking_id_seq TO booking_app;
