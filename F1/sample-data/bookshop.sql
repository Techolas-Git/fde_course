-- SQL Set 1 sample database: a small bookshop in Kochi. Load it:  psql -f sample-data/bookshop.sql
DROP TABLE IF EXISTS orders;
DROP TABLE IF EXISTS books;
DROP TABLE IF EXISTS customers;
CREATE TABLE customers (id SERIAL PRIMARY KEY, name TEXT NOT NULL, city TEXT NOT NULL);
CREATE TABLE books (id SERIAL PRIMARY KEY, title TEXT NOT NULL, author TEXT NOT NULL, price INTEGER NOT NULL);
CREATE TABLE orders (id SERIAL PRIMARY KEY, customer_id INTEGER REFERENCES customers(id),
                     book_id INTEGER REFERENCES books(id), qty INTEGER NOT NULL, order_date DATE NOT NULL);
INSERT INTO customers (name, city) VALUES
 ('Anjali Menon','Kochi'), ('Rahul Nair','Thrissur'), ('Fathima Beevi','Kozhikode'), ('Arjun Pillai','Kochi'),
 ('Sneha Varghese','Kottayam'), ('Meera Krishnan','Kochi'), ('Nikhil Joseph','Thrissur');
INSERT INTO books (title, author, price) VALUES
 ('Python for Beginners','R. Iyer',450), ('SQL in a Weekend','A. Thomas',299), ('Malayalam Short Stories','K. Nair',180),
 ('Linux Pocket Guide','S. Rao',350), ('Kerala Cookbook','L. George',520), ('Data Basics','R. Iyer',275);
INSERT INTO orders (customer_id, book_id, qty, order_date) VALUES
 (1,1,1,'2026-10-28'), (1,2,2,'2026-11-03'), (2,3,1,'2026-11-05'), (3,1,1,'2026-11-07'), (4,4,1,'2026-11-12'),
 (5,5,2,'2026-11-18'), (6,2,1,'2026-11-20'), (6,6,3,'2026-11-21'), (7,3,2,'2026-12-01'), (2,6,1,'2026-12-02');
