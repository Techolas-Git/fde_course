-- Self-study · a tiny data warehouse "star schema" built from the Kayal ETL tables (run the ETL first).
-- Facts (what happened, with numbers) in the middle; dimensions (who/what/when) around it.
DROP TABLE IF EXISTS fact_sales, dim_product, dim_branch, dim_date;
CREATE TABLE dim_branch  (branch_id text PRIMARY KEY, branch text, city text);
INSERT INTO dim_branch VALUES ('B1','Kochi – MG Road','Kochi'),('B5','Thrissur','Thrissur'),('B4','Kozhikode','Kozhikode');
CREATE TABLE dim_product (product_id text PRIMARY KEY, product text, category text);
INSERT INTO dim_product VALUES ('P01','Matta rice 5 kg','Groceries'),('P02','Coconut oil 1 L','Groceries'),('P03','Tea powder 500 g','Beverages'),
 ('P04','Filter coffee 250 g','Beverages'),('P05','Banana chips 200 g','Snacks'),('P06','Murukku 250 g','Snacks'),('P07','Sambar powder 200 g','Spices'),
 ('P08','Black pepper 100 g','Spices'),('P09','Toor dal 1 kg','Groceries'),('P10','Jaggery 1 kg','Groceries');
CREATE TABLE dim_date AS SELECT DISTINCT sale_date AS date_id, to_char(sale_date,'Dy') AS weekday, extract(month FROM sale_date)::int AS month FROM sales_lines;
CREATE TABLE fact_sales AS SELECT sale_date AS date_id, branch_id, product_id, qty, amount FROM sales_lines;
-- The question a manager asks: revenue by city and category
SELECT b.city, p.category, sum(f.amount) AS revenue
FROM fact_sales f JOIN dim_branch b USING (branch_id) JOIN dim_product p USING (product_id)
GROUP BY b.city, p.category ORDER BY b.city, revenue DESC;
