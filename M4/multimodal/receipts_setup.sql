-- M4.12 · where extracted receipts are stored. Run as a superuser from M4:
--   sudo -u postgres psql -f multimodal/receipts_setup.sql
DROP DATABASE IF EXISTS expenses;
DROP ROLE IF EXISTS receipt_app;
CREATE ROLE receipt_app LOGIN PASSWORD 'receipt_pw_change_me';
CREATE DATABASE expenses;
\connect expenses
CREATE TABLE receipts (
  id           SERIAL PRIMARY KEY,
  source_file  TEXT NOT NULL UNIQUE,          -- UNIQUE: re-running the extractor can't add duplicates
  merchant     TEXT NOT NULL,
  receipt_date DATE NOT NULL,
  receipt_no   TEXT,
  gst          NUMERIC(10,2),
  total        NUMERIC(10,2) NOT NULL CHECK (total > 0),
  payment_mode TEXT NOT NULL,
  items        JSONB NOT NULL,
  needs_review BOOLEAN NOT NULL DEFAULT false,
  created_at   TIMESTAMP NOT NULL DEFAULT now()
);
GRANT CONNECT ON DATABASE expenses TO receipt_app;
GRANT USAGE ON SCHEMA public TO receipt_app;
GRANT SELECT, INSERT, UPDATE ON receipts TO receipt_app;
GRANT USAGE ON SEQUENCE receipts_id_seq TO receipt_app;
