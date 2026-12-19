-- SQL Set 2 sample database: students, courses, enrolments.
-- Works in PostgreSQL (psql -f sql_set2_schema.sql) and in SQLite (sqlite3 set2.db < sql_set2_schema.sql).
DROP TABLE IF EXISTS enrolments;
DROP TABLE IF EXISTS students;
DROP TABLE IF EXISTS courses;

CREATE TABLE students (
  id INTEGER PRIMARY KEY,
  name TEXT NOT NULL,
  city TEXT NOT NULL
);

CREATE TABLE courses (
  id INTEGER PRIMARY KEY,
  title TEXT NOT NULL,
  fee INTEGER NOT NULL            -- in rupees
);

CREATE TABLE enrolments (
  student_id INTEGER REFERENCES students(id),
  course_id INTEGER REFERENCES courses(id),
  marks INTEGER,                  -- NULL = exam not taken yet
  PRIMARY KEY (student_id, course_id)
);

INSERT INTO students (id, name, city) VALUES
  (1, 'Anu', 'Kochi'), (2, 'Basil', 'Thrissur'), (3, 'Chitra', 'Kochi'), (4, 'Deepak', 'Kozhikode'),
  (5, 'Elsa', 'Kottayam'), (6, 'Faisal', 'Kozhikode'), (7, 'Gayathri', 'Thrissur'), (8, 'Hari', 'Kochi');

INSERT INTO courses (id, title, fee) VALUES
  (1, 'Python Basics', 8000), (2, 'SQL for Analysts', 6000), (3, 'React Frontend', 12000), (4, 'Cloud Fundamentals', 15000);

INSERT INTO enrolments (student_id, course_id, marks) VALUES
  (1, 1, 88), (1, 2, 76), (2, 1, 54), (2, 3, 67), (3, 2, 91), (3, 3, 82), (3, 1, 79),
  (4, 1, 45), (5, 3, NULL), (6, 2, 63), (6, 1, 71), (7, 3, 95);
-- Hari (8) has no enrolments. Cloud Fundamentals (4) has no students.
