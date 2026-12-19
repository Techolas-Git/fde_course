-- SQL Set 7 · mixed review · setup (PostgreSQL)
-- A small Kerala used-car dealer: 3 branches, 16 cars, 14 enquiries. Synthetic data made for the course.
-- Run:  psql -d practice -f sql_set7_setup.sql
DROP TABLE IF EXISTS enquiries, cars, branches;

CREATE TABLE branches (
    branch_id  int PRIMARY KEY,
    city       text NOT NULL,
    manager    text NOT NULL
);

CREATE TABLE cars (
    car_id      text PRIMARY KEY,
    branch_id   int REFERENCES branches(branch_id),
    brand       text NOT NULL,
    model       text NOT NULL,
    year        int  NOT NULL,
    fuel        text NOT NULL,
    km_driven   int,                       -- NULL = odometer not recorded
    price_lakh  numeric(6,2) NOT NULL,     -- asking price, ₹ lakh
    listed_on   date NOT NULL,
    sold_on     date                       -- NULL = still for sale
);

CREATE TABLE enquiries (
    enquiry_id    int PRIMARY KEY,
    car_id        text REFERENCES cars(car_id),
    customer      text NOT NULL,
    enquired_on   date NOT NULL,
    channel       text NOT NULL            -- 'WhatsApp', 'Walk-in', 'OLX', 'Phone'
);

INSERT INTO branches VALUES
 (1, 'Kochi', 'Thomas Mathew'), (2, 'Thrissur', 'Lekha Nair'), (3, 'Kozhikode', 'Faisal Rahman');

INSERT INTO cars VALUES
 ('C01', 1, 'Maruti',  'Swift',    2019, 'Petrol', 42000,  5.40, '2026-08-02', '2026-08-20'),
 ('C02', 1, 'Hyundai', 'Creta',    2021, 'Diesel', 38000, 13.90, '2026-08-05', NULL),
 ('C03', 1, 'Toyota',  'Innova',   2017, 'Diesel', 121000, 14.50, '2026-08-11', '2026-09-30'),
 ('C04', 1, 'Honda',   'City',     2020, 'Petrol', NULL,   9.20, '2026-09-01', NULL),
 ('C05', 1, 'Maruti',  'Baleno',   2022, 'Petrol', 18000,  7.80, '2026-09-14', '2026-09-22'),
 ('C06', 1, 'Tata',    'Nexon EV', 2023, 'Electric', 15000, 12.60, '2026-10-03', NULL),
 ('C07', 2, 'Maruti',  'Swift',    2016, 'Petrol', 88000,  3.60, '2026-08-03', '2026-08-15'),
 ('C08', 2, 'Hyundai', 'i20',      2019, 'Petrol', 51000,  6.10, '2026-08-21', '2026-10-02'),
 ('C09', 2, 'Mahindra','XUV500',   2018, 'Diesel', 97000, 10.40, '2026-09-09', NULL),
 ('C10', 2, 'Toyota',  'Glanza',   2021, 'Petrol', 27000,  7.20, '2026-10-12', '2026-10-25'),
 ('C11', 2, 'Kia',     'Seltos',   2022, 'Diesel', 30000, 15.20, '2026-10-20', NULL),
 ('C12', 3, 'Maruti',  'Ertiga',   2020, 'CNG',    64000,  8.30, '2026-08-08', '2026-09-03'),
 ('C13', 3, 'Hyundai', 'Venue',    2021, 'Petrol', 33000,  8.90, '2026-08-29', NULL),
 ('C14', 3, 'Toyota',  'Innova',   2019, 'Diesel', 76000, 18.70, '2026-09-18', '2026-10-28'),
 ('C15', 3, 'Honda',   'Amaze',    2018, 'Diesel', NULL,   5.90, '2026-10-06', NULL),
 ('C16', 3, 'Maruti',  'Swift',    2021, 'Petrol', 24000,  6.40, '2026-10-30', NULL);

INSERT INTO enquiries VALUES
 (1, 'C01', 'Anu Joseph',     '2026-08-04', 'WhatsApp'),
 (2, 'C01', 'Rahul Menon',    '2026-08-09', 'Walk-in'),
 (3, 'C02', 'Fathima Beevi',  '2026-08-12', 'OLX'),
 (4, 'C02', 'Arjun Pillai',   '2026-09-02', 'WhatsApp'),
 (5, 'C02', 'Sreelakshmi K',  '2026-10-10', 'Phone'),
 (6, 'C03', 'Joseph Varghese','2026-09-15', 'Walk-in'),
 (7, 'C05', 'Nikhil Das',     '2026-09-16', 'WhatsApp'),
 (8, 'C07', 'Meera Krishnan', '2026-08-05', 'OLX'),
 (9, 'C09', 'Vishnu Prasad',  '2026-09-20', 'Phone'),
 (10,'C09', 'Anu Joseph',     '2026-10-01', 'WhatsApp'),
 (11,'C12', 'Shabana Ali',    '2026-08-17', 'Walk-in'),
 (12,'C14', 'Thomas George',  '2026-10-02', 'WhatsApp'),
 (13,'C14', 'Divya Raj',      '2026-10-15', 'OLX'),
 (14,'C16', 'Rahul Menon',    '2026-11-02', 'WhatsApp');
