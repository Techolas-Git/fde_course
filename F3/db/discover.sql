-- F3.11 · Schema discovery on an unfamiliar database (Kurian Motors' dealer_db).
-- Run:  psql -d dealer_db -f db/dealer_db.sql   (once, to create it)
--       psql -d dealer_db -f db/discover.sql

-- 1. Which tables exist, and how many rows does each have?
SELECT table_name FROM information_schema.tables WHERE table_schema = 'public' ORDER BY table_name;
SELECT 'br_mstr' AS tbl, count(*) FROM br_mstr UNION ALL SELECT 'cust', count(*) FROM cust
UNION ALL SELECT 'stk_mstr', count(*) FROM stk_mstr UNION ALL SELECT 'sl_txn', count(*) FROM sl_txn;

-- 2. Columns and types of one table
SELECT column_name, data_type, is_nullable FROM information_schema.columns
WHERE table_name = 'stk_mstr' ORDER BY ordinal_position;

-- 3. Declared primary keys (the database tells us) — note: NO foreign keys are declared
SELECT tc.table_name, kcu.column_name, tc.constraint_type
FROM information_schema.table_constraints tc
JOIN information_schema.key_column_usage kcu ON tc.constraint_name = kcu.constraint_name
WHERE tc.table_schema = 'public' ORDER BY tc.table_name;

-- 4. Sample rows: what does the data look like?
SELECT * FROM stk_mstr ORDER BY stk_no LIMIT 3;

-- 5. Test a guessed join key: does every sale point at a real stock row?
SELECT count(*) AS sales, count(s.stk_no) AS matched FROM sl_txn t LEFT JOIN stk_mstr s ON s.stk_no = t.stk_no;
SELECT t.* FROM sl_txn t LEFT JOIN stk_mstr s ON s.stk_no = t.stk_no WHERE s.stk_no IS NULL;
