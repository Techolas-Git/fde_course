-- F3.08 · window functions demo (run 00_setup.sql first)

-- GROUP BY squashes rows: one row per locality
SELECT locality, ROUND(AVG(price_lakh), 1) AS avg_price
FROM houses
GROUP BY locality
ORDER BY avg_price DESC
LIMIT 4;
/* Output (PostgreSQL 16):
     locality     | avg_price 
------------------+-----------
 Panampilly Nagar |     154.9
 Palarivattom     |     122.9
 Edappally        |     119.2
 Kaloor           |     114.8
(4 rows)
*/

-- A window keeps every row and adds the locality average beside it
SELECT house_id, locality, price_lakh,
       ROUND(AVG(price_lakh)
             OVER (PARTITION BY locality), 1) AS locality_avg,
       ROUND(price_lakh - AVG(price_lakh)
             OVER (PARTITION BY locality), 1) AS vs_avg
FROM houses
ORDER BY house_id
LIMIT 5;
/* Output (PostgreSQL 16):
 house_id |   locality   | price_lakh | locality_avg | vs_avg 
----------+--------------+------------+--------------+--------
 H0001    | Thrikkakara  |       55.3 |         88.6 |  -33.3
 H0002    | Edappally    |      153.4 |        119.2 |   34.2
 H0003    | Aluva        |       98.9 |         78.9 |   20.0
 H0004    | Tripunithura |       94.5 |         94.2 |    0.3
 H0005    | Kakkanad     |      120.4 |        101.2 |   19.2
(5 rows)
*/

-- Forgot PARTITION BY: the window covers the whole table
SELECT house_id, locality, price_lakh,
       ROUND(AVG(price_lakh) OVER (), 1) AS avg_of_everything
FROM houses
ORDER BY house_id
LIMIT 3;
/* Output (PostgreSQL 16):
 house_id |  locality   | price_lakh | avg_of_everything 
----------+-------------+------------+-------------------
 H0001    | Thrikkakara |       55.3 |             103.5
 H0002    | Edappally   |      153.4 |             103.5
 H0003    | Aluva       |       98.9 |             103.5
(3 rows)
*/

-- Demo: rank localities by median price
WITH m AS (
  SELECT locality,
         PERCENTILE_CONT(0.5) WITHIN GROUP
           (ORDER BY price_lakh)::numeric(6,1) AS median_price
  FROM houses GROUP BY locality)
SELECT locality, median_price,
       RANK() OVER (ORDER BY median_price DESC) AS price_rank
FROM m ORDER BY price_rank LIMIT 5;
/* Output (PostgreSQL 16):
     locality     | median_price | price_rank 
------------------+--------------+------------
 Panampilly Nagar |        145.4 |          1
 Edappally        |        123.0 |          2
 Kaloor           |        117.2 |          3
 Palarivattom     |        112.7 |          4
 Vyttila          |        102.1 |          5
(5 rows)
*/

-- ROW_NUMBER vs RANK vs DENSE_RANK on ties
SELECT name, department, monthly_salary,
       ROW_NUMBER() OVER (ORDER BY monthly_salary DESC) AS rn,
       RANK()       OVER (ORDER BY monthly_salary DESC) AS rnk,
       DENSE_RANK() OVER (ORDER BY monthly_salary DESC) AS drnk
FROM employees
WHERE department = 'Sales'
ORDER BY rn;
/* Output (PostgreSQL 16):
     name      | department | monthly_salary | rn | rnk | drnk 
---------------+------------+----------------+----+-----+------
 Fathima Das   | Sales      |          41400 |  1 |   1 |    1
 Nikhil Thomas | Sales      |          41400 |  2 |   1 |    1
 Anjali Joseph | Sales      |          37200 |  3 |   3 |    2
 Meera Mathew  | Sales      |          36900 |  4 |   4 |    3
 Arjun Rahman  | Sales      |          31200 |  5 |   5 |    4
(5 rows)
*/

-- Top 2 houses by price in each locality (first 3 localities)
SELECT * FROM (
  SELECT locality, house_id, price_lakh,
         ROW_NUMBER() OVER (PARTITION BY locality
                            ORDER BY price_lakh DESC) AS rn
  FROM houses
) t
WHERE rn <= 2
  AND locality IN ('Aluva', 'Edappally', 'Kakkanad')
ORDER BY locality, rn;
/* Output (PostgreSQL 16):
 locality  | house_id | price_lakh | rn 
-----------+----------+------------+----
 Aluva     | H0055    |      546.7 |  1
 Aluva     | H0147    |      122.6 |  2
 Edappally | H0129    |      221.9 |  1
 Edappally | H0040    |      201.0 |  2
 Kakkanad  | H0448    |      514.4 |  1
 Kakkanad  | H0156    |      469.9 |  2
(6 rows)
*/

-- LAG: change from last month (whole chain)
SELECT month, revenue,
       LAG(revenue) OVER (ORDER BY month) AS prev_month,
       revenue - LAG(revenue) OVER (ORDER BY month) AS change
FROM chain_monthly
ORDER BY month
LIMIT 5;
/* Output (PostgreSQL 16):
   month    | revenue | prev_month | change 
------------+---------+------------+--------
 2025-01-01 |  490560 |            |       
 2025-02-01 |  455010 |     490560 | -35550
 2025-03-01 |  533655 |     455010 |  78645
 2025-04-01 |  516210 |     533655 | -17445
 2025-05-01 |  541460 |     516210 |  25250
(5 rows)
*/

-- Running total and 3-month moving average
SELECT month, revenue,
       SUM(revenue) OVER (ORDER BY month) AS running_total,
       ROUND(AVG(revenue) OVER (ORDER BY month
         ROWS BETWEEN 2 PRECEDING AND CURRENT ROW)) AS avg_3m
FROM chain_monthly
ORDER BY month
LIMIT 5;
/* Output (PostgreSQL 16):
   month    | revenue | running_total | avg_3m 
------------+---------+---------------+--------
 2025-01-01 |  490560 |        490560 | 490560
 2025-02-01 |  455010 |        945570 | 472785
 2025-03-01 |  533655 |       1479225 | 493075
 2025-04-01 |  516210 |       1995435 | 501625
 2025-05-01 |  541460 |       2536895 | 530442
(5 rows)
*/

