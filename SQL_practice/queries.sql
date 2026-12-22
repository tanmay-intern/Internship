-- Solutions for the college schema (MySQL 8).
-- Setup: CREATE DATABASE collegedb; USE collegedb;
--        then run create_table.sql and insert_records.sql, then this file.
USE collegedb;

-- ===== Lesson 3: Basic queries =====
-- L3.1 Students from Pune
SELECT * FROM students WHERE city = 'Pune';
-- L3.2 Admitted after 2023
SELECT * FROM students WHERE admission_year > 2023;
-- L3.3 Names starting with A
SELECT * FROM students WHERE student_name LIKE 'A%';
-- L3.4 Alphabetical order
SELECT * FROM students ORDER BY student_name;
-- L3.5 Born 2003 to 2006
SELECT * FROM students WHERE date_of_birth BETWEEN '2003-01-01' AND '2006-12-31';
-- L3.6 Total students
SELECT COUNT(*) AS total_students FROM students;
-- L3.7 Average faculty salary
SELECT ROUND(AVG(salary), 2) AS average_salary FROM faculty;
-- L3.8 Highest and lowest marks
SELECT MAX(marks_obtained) AS highest, MIN(marks_obtained) AS lowest FROM results;
-- L3.9 Students per course
SELECT c.course_name, COUNT(e.student_id) AS students
FROM courses c LEFT JOIN enrollments e ON c.course_id = e.course_id
GROUP BY c.course_id, c.course_name ORDER BY c.course_id;
-- L3.10 Students in no course
SELECT s.student_id, s.student_name
FROM students s LEFT JOIN enrollments e ON s.student_id = e.student_id
WHERE e.student_id IS NULL;

-- ===== Lesson 4: Joins =====
-- L4.1 Student names with course names
SELECT s.student_name, c.course_name
FROM students s
JOIN enrollments e ON s.student_id = e.student_id
JOIN courses c ON e.course_id = c.course_id
ORDER BY s.student_id;
-- L4.2 Faculty with departments
SELECT f.faculty_name, d.department_name
FROM faculty f JOIN departments d ON f.department_id = d.department_id
ORDER BY f.faculty_id;
-- L4.3 Subjects with courses
SELECT sb.subject_name, c.course_name
FROM subjects sb JOIN courses c ON sb.course_id = c.course_id
ORDER BY sb.subject_id;
-- L4.4 Student, subject and marks
SELECT s.student_name, sb.subject_name, x.exam_name, r.marks_obtained, x.max_marks
FROM results r
JOIN students s ON r.student_id = s.student_id
JOIN exams x ON r.exam_id = x.exam_id
JOIN subjects sb ON x.subject_id = sb.subject_id
ORDER BY r.result_id;
-- L4.5 All students, enrolled or not
SELECT s.student_name, c.course_name
FROM students s
LEFT JOIN enrollments e ON s.student_id = e.student_id
LEFT JOIN courses c ON e.course_id = c.course_id
ORDER BY s.student_id;
-- L4.6 Course-wise enrollment, including empty courses
SELECT c.course_name, s.student_name, e.enrollment_date
FROM enrollments e
JOIN students s ON e.student_id = s.student_id
RIGHT JOIN courses c ON e.course_id = c.course_id
ORDER BY c.course_name, s.student_name;
-- L4.7 More than two examinations
SELECT s.student_name, COUNT(*) AS exams_taken
FROM students s JOIN results r ON s.student_id = r.student_id
GROUP BY s.student_id, s.student_name
HAVING COUNT(*) > 2 ORDER BY s.student_id;

-- ===== Lesson 5: Aggregates and grouping =====
-- L5.1 Average marks per subject
SELECT sb.subject_name, ROUND(AVG(r.marks_obtained), 2) AS avg_marks,
       ROUND(AVG(r.marks_obtained * 100 / x.max_marks), 2) AS avg_percent
FROM results r
JOIN exams x ON r.exam_id = x.exam_id
JOIN subjects sb ON x.subject_id = sb.subject_id
GROUP BY sb.subject_id, sb.subject_name ORDER BY sb.subject_id;
-- L5.2 Maximum marks in each exam
SELECT x.exam_name, MAX(r.marks_obtained) AS top_marks
FROM exams x LEFT JOIN results r ON x.exam_id = r.exam_id
GROUP BY x.exam_id, x.exam_name ORDER BY x.exam_id;
-- L5.3 Students per department (home department)
SELECT d.department_name, COUNT(s.student_id) AS total_students
FROM departments d LEFT JOIN students s ON d.department_id = s.department_id
GROUP BY d.department_id, d.department_name ORDER BY d.department_id;
-- L5.4 Courses with more than five students
SELECT c.course_name, COUNT(*) AS students
FROM courses c JOIN enrollments e ON c.course_id = e.course_id
GROUP BY c.course_id, c.course_name HAVING COUNT(*) > 5;
-- L5.5 Average marks of every student
SELECT s.student_name, ROUND(AVG(r.marks_obtained), 2) AS avg_marks
FROM students s JOIN results r ON s.student_id = r.student_id
GROUP BY s.student_id, s.student_name ORDER BY s.student_id;
-- L5.6 Pass and fail counts (pass = 40%)
SELECT sb.subject_name,
  SUM(CASE WHEN r.marks_obtained * 100 / x.max_marks >= 40 THEN 1 ELSE 0 END) AS passed,
  SUM(CASE WHEN r.marks_obtained * 100 / x.max_marks <  40 THEN 1 ELSE 0 END) AS failed
FROM results r
JOIN exams x ON r.exam_id = x.exam_id
JOIN subjects sb ON x.subject_id = sb.subject_id
GROUP BY sb.subject_id, sb.subject_name ORDER BY sb.subject_id;
-- L5.7 Department with the highest average salary
SELECT d.department_name, ROUND(AVG(f.salary), 2) AS avg_salary
FROM departments d JOIN faculty f ON d.department_id = f.department_id
GROUP BY d.department_id, d.department_name
ORDER BY avg_salary DESC LIMIT 1;

-- ===== Lesson 6: Subqueries =====
-- L6.1 Students with a score above the overall average
SELECT DISTINCT s.student_name
FROM students s
JOIN results r ON s.student_id = r.student_id
JOIN exams x ON r.exam_id = x.exam_id
WHERE r.marks_obtained * 100 / x.max_marks >
      (SELECT AVG(r2.marks_obtained * 100 / x2.max_marks)
       FROM results r2 JOIN exams x2 ON r2.exam_id = x2.exam_id);
-- L6.2 Highest scorer in Database Management
SELECT s.student_name, r.marks_obtained
FROM students s
JOIN results r ON s.student_id = r.student_id
JOIN exams x ON r.exam_id = x.exam_id
JOIN subjects sb ON x.subject_id = sb.subject_id
WHERE sb.subject_name = 'Database Management'
  AND r.marks_obtained * 100 / x.max_marks =
      (SELECT MAX(r2.marks_obtained * 100 / x2.max_marks)
       FROM results r2
       JOIN exams x2 ON r2.exam_id = x2.exam_id
       JOIN subjects sb2 ON x2.subject_id = sb2.subject_id
       WHERE sb2.subject_name = 'Database Management');
-- L6.3 Courses above the average enrollment
SELECT c.course_name, COUNT(e.student_id) AS students
FROM courses c LEFT JOIN enrollments e ON c.course_id = e.course_id
GROUP BY c.course_id, c.course_name
HAVING COUNT(e.student_id) >
  (SELECT AVG(cnt) FROM
     (SELECT COUNT(e2.student_id) AS cnt
      FROM courses c2 LEFT JOIN enrollments e2 ON c2.course_id = e2.course_id
      GROUP BY c2.course_id) AS t);
-- L6.4 Faculty earning above average
SELECT faculty_name, salary FROM faculty
WHERE salary > (SELECT AVG(salary) FROM faculty);
-- L6.5 Never appeared for an exam
SELECT s.student_name FROM students s
WHERE NOT EXISTS (SELECT 1 FROM results r WHERE r.student_id = s.student_id);

-- ===== Lesson 7: Advanced SQL =====
-- L7.1 View: student, course, enrollment date
CREATE VIEW vw_student_enrollment AS
SELECT s.student_id, s.student_name, s.city, c.course_name, e.enrollment_date
FROM students s
JOIN enrollments e ON s.student_id = e.student_id
JOIN courses c ON e.course_id = c.course_id;
SELECT * FROM vw_student_enrollment ORDER BY student_id;
-- L7.2 View: student-wise averages
CREATE VIEW vw_student_average AS
SELECT s.student_id, s.student_name,
       ROUND(AVG(r.marks_obtained), 2) AS avg_marks,
       ROUND(AVG(r.marks_obtained * 100 / x.max_marks), 2) AS avg_percent
FROM students s
JOIN results r ON s.student_id = r.student_id
JOIN exams x ON r.exam_id = x.exam_id
GROUP BY s.student_id, s.student_name;
SELECT * FROM vw_student_average ORDER BY student_id;

DELIMITER //
-- L7.3 Procedure: results for one student
CREATE PROCEDURE get_student_result(IN p_student_id INT)
BEGIN
  SELECT s.student_name, sb.subject_name, x.exam_name, r.marks_obtained, x.max_marks
  FROM students s
  JOIN results r ON s.student_id = r.student_id
  JOIN exams x ON r.exam_id = x.exam_id
  JOIN subjects sb ON x.subject_id = sb.subject_id
  WHERE s.student_id = p_student_id
  ORDER BY x.exam_id;
END //
-- L7.4 Function: percentage
CREATE FUNCTION fn_percentage(p_marks DECIMAL(7,2), p_max DECIMAL(7,2))
RETURNS DECIMAL(5,2)
DETERMINISTIC NO SQL
BEGIN
  RETURN ROUND(p_marks * 100 / p_max, 2);
END //
-- L7.5 Triggers: block marks above the maximum
CREATE TRIGGER trg_check_marks_insert BEFORE INSERT ON results FOR EACH ROW
BEGIN
  DECLARE v_max INT;
  SELECT max_marks INTO v_max FROM exams WHERE exam_id = NEW.exam_id;
  IF NEW.marks_obtained > v_max THEN
    SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Marks cannot exceed maximum marks';
  END IF;
END //
CREATE TRIGGER trg_check_marks_update BEFORE UPDATE ON results FOR EACH ROW
BEGIN
  DECLARE v_max INT;
  SELECT max_marks INTO v_max FROM exams WHERE exam_id = NEW.exam_id;
  IF NEW.marks_obtained > v_max THEN
    SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Marks cannot exceed maximum marks';
  END IF;
END //
DELIMITER ;

CALL get_student_result(1);

-- L7.6 Index. (student_id, exam_id) is already indexed by uq_student_exam,
--      so index the exam-wise ranking lookup instead.
CREATE INDEX idx_results_exam_marks ON results (exam_id, marks_obtained);
-- L7.7 CASE: grade categories
SELECT student_name, avg_percent,
  CASE WHEN avg_percent >= 75 THEN 'Distinction'
       WHEN avg_percent >= 60 THEN 'First Class'
       WHEN avg_percent >= 40 THEN 'Pass'
       ELSE 'Fail' END AS category
FROM vw_student_average ORDER BY avg_percent DESC, student_name;

-- ===== Lesson 8: Reports =====
-- L8.1 Top 5 students
SELECT student_name, avg_percent FROM vw_student_average
ORDER BY avg_percent DESC, student_name LIMIT 5;
-- L8.2 Subject-wise performance
SELECT sb.subject_name, COUNT(*) AS attempts,
  ROUND(AVG(fn_percentage(r.marks_obtained, x.max_marks)), 2) AS avg_pct,
  MAX(fn_percentage(r.marks_obtained, x.max_marks)) AS top_pct,
  MIN(fn_percentage(r.marks_obtained, x.max_marks)) AS low_pct,
  ROUND(100 * SUM(fn_percentage(r.marks_obtained, x.max_marks) >= 40) / COUNT(*), 1) AS pass_rate
FROM results r
JOIN exams x ON r.exam_id = x.exam_id
JOIN subjects sb ON x.subject_id = sb.subject_id
GROUP BY sb.subject_id, sb.subject_name ORDER BY avg_pct DESC;
-- L8.3 Course-wise enrollment with share
SELECT c.course_name, COUNT(e.student_id) AS students,
  ROUND(100 * COUNT(e.student_id) / (SELECT COUNT(*) FROM enrollments), 1) AS share_pct
FROM courses c LEFT JOIN enrollments e ON c.course_id = e.course_id
GROUP BY c.course_id, c.course_name ORDER BY students DESC, c.course_id;
-- L8.4 Most exam attempts
WITH attempts AS (SELECT student_id, COUNT(*) AS total FROM results GROUP BY student_id)
SELECT s.student_name, a.total
FROM attempts a JOIN students s ON s.student_id = a.student_id
WHERE a.total = (SELECT MAX(total) FROM attempts) ORDER BY s.student_id;
-- L8.5 Department-wise strength (via course enrollment)
SELECT d.department_name, COUNT(DISTINCT e.student_id) AS strength
FROM departments d
LEFT JOIN courses c ON d.department_id = c.department_id
LEFT JOIN enrollments e ON c.course_id = e.course_id
GROUP BY d.department_id, d.department_name ORDER BY strength DESC, d.department_id;
-- L8.6 Below 40% in more than two subjects
SELECT s.student_name, COUNT(DISTINCT x.subject_id) AS weak_subjects
FROM students s
JOIN results r ON s.student_id = r.student_id
JOIN exams x ON r.exam_id = x.exam_id
WHERE fn_percentage(r.marks_obtained, x.max_marks) < 40
GROUP BY s.student_id, s.student_name
HAVING COUNT(DISTINCT x.subject_id) > 2;

-- ===== Practice questions =====
-- P1 Students from a city, youngest first (the sample data has nobody from Delhi)
SELECT * FROM students WHERE city = 'Mumbai' ORDER BY date_of_birth DESC;
-- P2 Subjects per faculty member (the link runs through exams)
SELECT f.faculty_name, COUNT(DISTINCT x.subject_id) AS subjects
FROM faculty f LEFT JOIN exams x ON f.faculty_id = x.faculty_id
GROUP BY f.faculty_id, f.faculty_name ORDER BY f.faculty_id;
-- P3 Courses with no enrolled students
SELECT c.course_name FROM courses c
LEFT JOIN enrollments e ON c.course_id = e.course_id
WHERE e.course_id IS NULL;
-- P4 Second highest faculty salary
SELECT MAX(salary) AS second_highest FROM faculty
WHERE salary < (SELECT MAX(salary) FROM faculty);
-- P5 Total marks and total maximum marks per student
SELECT s.student_name, SUM(r.marks_obtained) AS total_marks, SUM(x.max_marks) AS total_max
FROM students s
JOIN results r ON s.student_id = r.student_id
JOIN exams x ON r.exam_id = x.exam_id
GROUP BY s.student_id, s.student_name ORDER BY s.student_id;
