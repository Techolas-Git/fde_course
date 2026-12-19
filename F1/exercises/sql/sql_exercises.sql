-- F1.16 SQL exercises. Write your answer under each question, then run:
--     psql -f exercises/sql/sql_exercises.sql
-- Exercises 3-10 use sample-data/school.sql (load it first). Exercises 1-2 build a practice copy.

-- 1. Create a table `hostel_rooms` with: id (SERIAL primary key), room_no (TEXT, unique, not null),
--    beds (INTEGER), rent (INTEGER, rupees per month).

-- 2. Insert 3 rooms: A101 with 2 beds at ₹4500, A102 with 3 beds at ₹3800, B201 with 1 bed at ₹6000.
--    Then SELECT everything from hostel_rooms.

-- 3. List the name and marks of every student from Kochi.

-- 4. List all students sorted by marks, highest first.

-- 5. Show the top 3 students by marks (name and marks only).

-- 6. How many students are enrolled in each course? Show course_id and the count.

-- 7. The average enrolment marks per course_id, rounded to 1 decimal place.

-- 8. Gokul Suresh re-sat his exam and now has 68 marks. Update his row in students.

-- 9. Vishnu Das left the course. Delete his enrolments, then delete him from students.
--    (Why does the order matter? Write your answer as an SQL comment.)

-- 10. Join students to the courses they've taken: student name, course title, enrolment marks,
--     sorted by student name then course title.
