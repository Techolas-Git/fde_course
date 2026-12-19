-- F3.08 · load the course tables into PostgreSQL
-- Run from the F3/sql folder:  createdb f3data  then  psql -d f3data -f 00_setup.sql
DROP TABLE IF EXISTS sales, products, branches, houses, employees CASCADE;

CREATE TABLE houses (
  house_id TEXT PRIMARY KEY, locality TEXT, bedrooms INT, area_sqft INT, bathrooms NUMERIC,
  age_years INT, furnishing TEXT, distance_to_city_km NUMERIC, listed_date DATE, price_lakh NUMERIC
);
CREATE TABLE branches (branch_id TEXT PRIMARY KEY, branch TEXT, district TEXT, opened DATE);
CREATE TABLE products (product_id TEXT PRIMARY KEY, product TEXT, category TEXT, unit_price INT);
CREATE TABLE sales (
  sale_id TEXT PRIMARY KEY, sale_date DATE, branch_id TEXT REFERENCES branches,
  product_id TEXT REFERENCES products, qty INT, unit_price INT, amount INT
);
CREATE TABLE employees (emp_id INT PRIMARY KEY, name TEXT, department TEXT, monthly_salary INT);

\copy houses FROM '../data/kochi_housing.csv' CSV HEADER
\copy branches FROM '../data/kayal_branches.csv' CSV HEADER
\copy products FROM '../data/kayal_products.csv' CSV HEADER
\copy sales FROM '../data/kayal_sales_2025.csv' CSV HEADER
\copy employees FROM '../data/employees.csv' CSV HEADER

-- one row per branch per month: the table most window exercises use
CREATE VIEW monthly_sales AS
SELECT b.branch, date_trunc('month', s.sale_date)::date AS month, SUM(s.amount) AS revenue
FROM sales s JOIN branches b USING (branch_id)
GROUP BY b.branch, date_trunc('month', s.sale_date);

CREATE VIEW chain_monthly AS
SELECT month, SUM(revenue) AS revenue FROM monthly_sales GROUP BY month;
