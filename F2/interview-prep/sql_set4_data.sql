-- SQL Set 4 sample data: a training institute in Kochi. Works in PostgreSQL and SQLite.
CREATE TABLE students (id INTEGER PRIMARY KEY, name TEXT NOT NULL, city TEXT NOT NULL, joined DATE NOT NULL);
CREATE TABLE courses  (id INTEGER PRIMARY KEY, title TEXT NOT NULL, fee_rs INTEGER NOT NULL);
CREATE TABLE enrolments (id INTEGER PRIMARY KEY, student_id INTEGER REFERENCES students(id), course_id INTEGER REFERENCES courses(id), status TEXT NOT NULL);
CREATE TABLE payments (id INTEGER PRIMARY KEY, enrolment_id INTEGER REFERENCES enrolments(id), amount_rs INTEGER NOT NULL, paid_on DATE NOT NULL);

INSERT INTO students VALUES
 (1, 'Anu', 'Kochi', '2026-08-01'), (2, 'Rahul', 'Thrissur', '2026-08-03'), (3, 'Meera', 'Kochi', '2026-08-10'),
 (4, 'Arjun', 'Kozhikode', '2026-09-01'), (5, 'Fathima', 'Kochi', '2026-09-05'), (6, 'Vishnu', 'Kollam', '2026-09-20');
INSERT INTO courses VALUES (1, 'FDE Program', 90000), (2, 'Data Analytics', 45000), (3, 'Web Basics', 20000);
INSERT INTO enrolments VALUES
 (1, 1, 1, 'active'), (2, 2, 1, 'active'), (3, 3, 2, 'completed'), (4, 4, 3, 'dropped'),
 (5, 5, 1, 'active'), (6, 5, 3, 'completed'), (7, 6, 2, 'active');
INSERT INTO payments VALUES
 (1, 1, 30000, '2026-08-01'), (2, 1, 30000, '2026-09-01'), (3, 2, 90000, '2026-08-03'), (4, 3, 45000, '2026-08-10'),
 (5, 4, 5000, '2026-09-01'), (6, 5, 30000, '2026-09-05'), (7, 6, 20000, '2026-09-05'), (8, 7, 15000, '2026-09-20');
