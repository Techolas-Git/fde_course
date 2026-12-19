-- M4.11 · Layer 1 of SQL safety: the agent connects as a READ-ONLY user.
-- Run as a superuser AFTER setup_kayal.sql:   sudo -u postgres psql -d kayal -f data_agent/readonly_user.sql
DROP OWNED BY analyst_ro;            -- (clears old grants if you run this twice; errors harmlessly the first time)
DROP ROLE IF EXISTS analyst_ro;
CREATE ROLE analyst_ro LOGIN PASSWORD 'ro_pw_change_me';

-- can connect and read, nothing else
REVOKE ALL ON DATABASE kayal FROM PUBLIC;
GRANT CONNECT ON DATABASE kayal TO analyst_ro;
REVOKE CREATE ON SCHEMA public FROM PUBLIC;
GRANT USAGE ON SCHEMA public TO analyst_ro;
GRANT SELECT ON branches, products, sales TO analyst_ro;

-- belt and braces: every session is read-only and every query stops after 3 seconds
ALTER ROLE analyst_ro SET default_transaction_read_only = on;
ALTER ROLE analyst_ro SET statement_timeout = '3s';
