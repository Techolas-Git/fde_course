-- SQL Set 6 · Cleaning in SQL. Kayal Mart loyalty sign-ups, typed in by staff at three branches (synthetic).
-- Run once:  psql -d f3etl -f sql/sql_set6_setup.sql
DROP TABLE IF EXISTS raw_signups;
CREATE TABLE raw_signups (signup_id int PRIMARY KEY, full_name text, email text, phone text, city text, age text, signed_up date);
INSERT INTO raw_signups VALUES
 (1, '  anjali nair', 'Anjali.Nair@gmail.com', '+91 98470 12345', 'Kochi', '24', '2025-09-01'),
 (2, 'RAHUL MENON ', 'rahul.menon@yahoo.in', '9847055501', 'cochin', '31', '2025-09-02'),
 (3, 'Fathima Beevi', 'fathima.b@gmail.com', '', 'Ernakulam', '', '2025-09-03'),
 (4, 'Joseph  Thomas', 'joseph.t@outlook.com', '098470-77712', 'Trichur', '45', '2025-09-03'),
 (5, 'anjali nair', 'anjali.nair@gmail.com ', '98470 12345', 'Kochi ', '24', '2025-10-15'),
 (6, 'Lakshmi Pillai', 'lakshmi.p@gmail.com', '9746011122', NULL, '52', '2025-09-05'),
 (7, 'Arjun Das', 'arjun.das@gmail.com', '9061234567', 'Calicut', 'NA', '2025-09-06'),
 (8, 'Sneha Varghese', 'SNEHA.V@GMAIL.COM', '+919895000111', 'Thrissur', '19', '2025-09-07'),
 (9, 'Mohammed Rafi', 'rafi.m@gmail.com', '9895 222 333', 'Kozhikode', '38', '2025-09-08'),
 (10, 'sneha varghese', 'sneha.v@gmail.com', '9895000111', 'thrissur', '19', '2025-11-02'),
 (11, 'Divya Krishnan', 'divya.k@gmail.com', '-', 'EKM', '27', '2025-09-10'),
 (12, 'Vishnu Prasad', 'vishnu.p@gmail.com', '9447123456', 'Kochi', '200', '2025-09-11');
