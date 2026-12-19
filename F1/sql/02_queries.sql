-- F1.16 lesson: asking questions with SELECT (run after 01_subscribers.sql)

-- 1. Everything in a table
SELECT * FROM cities;

-- 2. Only some columns, only some rows
SELECT name, max_temp FROM subscribers WHERE city_id = 1;

-- 3. Sort and limit: the 3 newest subscribers
SELECT name, joined_on FROM subscribers ORDER BY joined_on DESC LIMIT 3;

-- 4. Change a row (always with WHERE!)
UPDATE subscribers SET max_temp = 36.0 WHERE name = 'Rahul Nair';

-- 5. Remove a row (always with WHERE!)
DELETE FROM subscribers WHERE name = 'Vishnu Das';

-- 6. Group and count: how many subscribers per city id?
SELECT city_id, COUNT(*) AS people, ROUND(AVG(max_temp), 1) AS avg_limit, MAX(max_temp) AS highest
FROM subscribers
GROUP BY city_id
ORDER BY city_id;

-- 7. JOIN: put the city name next to each subscriber
SELECT s.name, c.name AS city, c.district
FROM subscribers AS s
JOIN cities AS c ON s.city_id = c.id
ORDER BY c.name, s.name;
