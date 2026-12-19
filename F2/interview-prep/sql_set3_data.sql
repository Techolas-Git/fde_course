-- SQL Set 3 data: orders at a small tiffin service in Kochi.  psql -f sql_set3_data.sql
DROP TABLE IF EXISTS orders;
CREATE TABLE orders (
    id         SERIAL PRIMARY KEY,
    customer   TEXT NOT NULL,
    area       TEXT NOT NULL,
    item       TEXT NOT NULL,
    qty        INT  NOT NULL,
    price      INT  NOT NULL,      -- rupees per unit
    order_date DATE NOT NULL
);
INSERT INTO orders (customer, area, item, qty, price, order_date) VALUES
('Anjali',  'Kakkanad',   'Meals',        2, 90,  '2026-11-02'),
('Anjali',  'Kakkanad',   'Appam & stew', 1, 110, '2026-11-03'),
('Rahul',   'Edappally',  'Meals',        3, 90,  '2026-11-02'),
('Rahul',   'Edappally',  'Biryani',      1, 180, '2026-11-05'),
('Fathima', 'Kakkanad',   'Biryani',      2, 180, '2026-11-05'),
('Fathima', 'Kakkanad',   'Meals',        1, 90,  '2026-11-06'),
('Meera',   'Fort Kochi', 'Appam & stew', 2, 110, '2026-11-03'),
('Meera',   'Fort Kochi', 'Meals',        1, 90,  '2026-11-07'),
('Arjun',   'Vyttila',    'Meals',        4, 90,  '2026-11-04'),
('Arjun',   'Vyttila',    'Biryani',      2, 180, '2026-11-06'),
('Arjun',   'Vyttila',    'Puttu',        2, 60,  '2026-11-07'),
('Sneha',   'Edappally',  'Puttu',        1, 60,  '2026-11-04'),
('Sneha',   'Edappally',  'Meals',        2, 90,  '2026-11-07'),
('Joseph',  'Fort Kochi', 'Biryani',      1, 180, '2026-11-02');
