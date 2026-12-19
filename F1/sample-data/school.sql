-- Sample database for the F1.16 SQL exercises: students, courses, enrolments
-- Load it:  psql -f sample-data/school.sql
DROP TABLE IF EXISTS enrolments;
DROP TABLE IF EXISTS courses;
DROP TABLE IF EXISTS students;

CREATE TABLE students (
    id     SERIAL PRIMARY KEY,
    name   TEXT NOT NULL,
    city   TEXT NOT NULL,
    marks  INTEGER CHECK (marks BETWEEN 0 AND 100)
);
CREATE TABLE courses (
    id     SERIAL PRIMARY KEY,
    title  TEXT NOT NULL UNIQUE,
    fee    INTEGER NOT NULL           -- in rupees
);
CREATE TABLE enrolments (
    student_id  INTEGER REFERENCES students(id),
    course_id   INTEGER REFERENCES courses(id),
    marks       INTEGER CHECK (marks BETWEEN 0 AND 100),
    PRIMARY KEY (student_id, course_id)   -- one student can take a course only once
);

INSERT INTO students (name, city, marks) VALUES
 ('Anjali Menon', 'Kochi', 88), ('Rahul Nair', 'Thrissur', 72), ('Fathima Beevi', 'Kozhikode', 91),
 ('Arjun Pillai', 'Kochi', 65), ('Sneha Varghese', 'Kottayam', 79), ('Vishnu Das', 'Kochi', 58),
 ('Meera Krishnan', 'Thrissur', 94), ('Nikhil Joseph', 'Kannur', 70), ('Aisha Rahman', 'Kozhikode', 83),
 ('Gokul Suresh', 'Palakkad', 61);
INSERT INTO courses (title, fee) VALUES
 ('Python Basics', 4000), ('SQL for Beginners', 3500), ('Web APIs', 5000), ('Linux Shell', 3000);
INSERT INTO enrolments (student_id, course_id, marks) VALUES
 (1,1,90),(1,2,85),(2,1,70),(2,3,74),(3,1,95),(3,2,88),(3,3,92),(4,4,66),(5,2,80),
 (6,1,55),(7,1,97),(7,3,93),(8,4,72),(9,2,84),(9,4,81),(10,1,60);
