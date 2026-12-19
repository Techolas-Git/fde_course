-- M4.11 · the Kayal Mart database for the data analyst agent (same data as F3.06–F3.10).
-- Run ONCE as a PostgreSQL superuser, from the M4 folder:
--   sudo -u postgres psql -f data_agent/setup_kayal.sql          (Linux / WSL)
--   psql -d postgres -f data_agent/setup_kayal.sql               (Mac, Postgres.app)
DROP DATABASE IF EXISTS kayal;
DROP ROLE IF EXISTS kayal_owner;
CREATE ROLE kayal_owner LOGIN PASSWORD 'owner_pw_change_me';
CREATE DATABASE kayal OWNER kayal_owner;
\connect kayal
SET ROLE kayal_owner;

CREATE TABLE branches (branch_id TEXT PRIMARY KEY, branch TEXT NOT NULL, district TEXT NOT NULL, opened DATE);
CREATE TABLE products (product_id TEXT PRIMARY KEY, product TEXT NOT NULL, category TEXT NOT NULL, unit_price INT);
CREATE TABLE sales (
  sale_id TEXT PRIMARY KEY, sale_date DATE NOT NULL, branch_id TEXT REFERENCES branches,
  product_id TEXT REFERENCES products, qty INT, unit_price INT, amount INT
);
\copy branches FROM 'data/kayal_branches.csv' CSV HEADER
\copy products FROM 'data/kayal_products.csv' CSV HEADER
\copy sales FROM 'data/kayal_sales_2025.csv' CSV HEADER

COMMENT ON TABLE sales IS 'Every sale at Kayal Mart in 2025. amount = qty * unit_price, in rupees.';
COMMENT ON TABLE branches IS 'The 6 Kayal Mart branches in Kerala.';
COMMENT ON TABLE products IS 'The 16 products Kayal Mart sells.';
RESET ROLE;
