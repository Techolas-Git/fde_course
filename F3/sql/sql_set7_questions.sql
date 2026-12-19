-- SQL Set 7 · mixed review (PostgreSQL). Run sql_set7_setup.sql first, then write one query under each question.
-- Tables: branches(branch_id, city, manager) · cars(car_id, branch_id, brand, model, year, fuel, km_driven, price_lakh, listed_on, sold_on)
--         enquiries(enquiry_id, car_id, customer, enquired_on, channel)

-- Q1. Cars still for sale (sold_on is NULL), most expensive first. Show car_id, brand, model, price_lakh.

-- Q2. For each branch city: how many cars, and how many of them are sold.   Hint: COUNT(column) skips NULLs.

-- Q3. Average days to sell per branch city, sold cars only, 1 decimal place, fastest first.   Hint: date - date = days.

-- Q4. Brands with more than 2 cars. Most cars first.   Hint: HAVING.

-- Q5. Cars that have never had an enquiry.   Hint: LEFT JOIN, then keep rows where the enquiry side IS NULL.

-- Q6. Cars whose odometer wasn't recorded; show 'not recorded' instead of NULL.   Hint: COALESCE, and cast int to text.

-- Q7. Every Maruti with a price band: under 5 lakh / 5-8 lakh / 8 lakh+.   Hint: CASE WHEN.

-- Q8. The most expensive car in each branch.   Hint: ROW_NUMBER() OVER (PARTITION BY …).

-- Q9. Cars priced above their own branch's average price. Show the branch average to 2 decimals.   Hint: a CTE (WITH).

-- Q10. WhatsApp enquiries per month, and the change from the month before.   Hint: DATE_TRUNC, then LAG().
