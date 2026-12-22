-- SQL Practice
-- Step 4: Insert Sample Records

-- 1. Departments (4 records)
INSERT INTO departments VALUES
(1, 'Computer Science'),
(2, 'Information Technology'),
(3, 'Mechanical Engineering'),
(4, 'Electronics');

-- 2. Students (15 records)
INSERT INTO students VALUES
(1, 'Aarav Sharma', 'Pune', '2004-05-12', 2022, 1),
(2, 'Ananya Patil', 'Mumbai', '2003-08-20', 2023, 1),
(3, 'Rohan Deshmukh', 'Pune', '2005-02-15', 2024, 2),
(4, 'Aditi Kulkarni', 'Nashik', '2004-11-10', 2022, 2),
(5, 'Rahul Verma', 'Nagpur', '2006-01-25', 2024, 3),
(6, 'Sneha Joshi', 'Pune', '2003-06-18', 2023, 1),
(7, 'Arjun Mehta', 'Mumbai', '2005-09-05', 2024, 1),
(8, 'Priya Shah', 'Nashik', '2004-03-22', 2022, 2),
(9, 'Karan Singh', 'Pune', '2006-07-14', 2024, 3),
(10, 'Isha Gupta', 'Mumbai', '2003-12-30', 2023, 4),
(11, 'Vivek More', 'Nagpur', '2005-04-08', 2024, 1),
(12, 'Meera Nair', 'Pune', '2004-10-19', 2022, 2),
(13, 'Aditya Rao', 'Nashik', '2006-02-11', 2024, 3),
(14, 'Neha Pawar', 'Mumbai', '2003-07-27', 2023, 4),
(15, 'Sahil Khan', 'Pune', '2005-05-16', 2024, 1);

-- 3. Courses (5 records)
INSERT INTO courses VALUES
(1, 'BSc Computer Science', 1),
(2, 'BSc Information Technology', 2),
(3, 'BTech Mechanical', 3),
(4, 'BTech Electronics', 4),
(5, 'MSc Computer Science', 1);

-- 4. Subjects (10 records)
INSERT INTO subjects VALUES
(1, 'Database Management', 1),
(2, 'Python Programming', 1),
(3, 'Computer Networks', 1),
(4, 'Web Development', 2),
(5, 'Software Engineering', 2),
(6, 'Thermodynamics', 3),
(7, 'Machine Design', 3),
(8, 'Digital Electronics', 4),
(9, 'Microprocessors', 4),
(10, 'Advanced SQL', 5);

-- 5. Faculty (8 records)
INSERT INTO faculty VALUES
(1, 'Dr. Amit Joshi', 65000, 1),
(2, 'Prof. Neha Kulkarni', 55000, 1),
(3, 'Dr. Rajesh Patil', 60000, 2),
(4, 'Prof. Snehal Shah', 52000, 2),
(5, 'Dr. Vikram Rao', 70000, 3),
(6, 'Prof. Pooja Mehta', 58000, 3),
(7, 'Dr. Suresh Nair', 68000, 4),
(8, 'Prof. Kavita More', 54000, 4);

-- 6. Enrollments (14 records)
INSERT INTO enrollments VALUES
(1, 1, 1, '2024-07-01'),
(2, 2, 1, '2024-07-02'),
(3, 3, 2, '2024-07-03'),
(4, 4, 2, '2024-07-04'),
(5, 5, 3, '2024-07-05'),
(6, 6, 1, '2024-07-06'),
(7, 7, 1, '2024-07-07'),
(8, 8, 2, '2024-07-08'),
(9, 9, 3, '2024-07-09'),
(10, 10, 4, '2024-07-10'),
(11, 11, 1, '2024-07-11'),
(12, 12, 2, '2024-07-12'),
(13, 13, 3, '2024-07-13'),
(14, 14, 1, '2024-07-14');

-- Student 15 has intentionally not enrolled in any course.

-- 7. Exams (10 records)
INSERT INTO exams VALUES
(1, 'DBMS Final Exam', 1, 1, 100),
(2, 'Python Final Exam', 2, 2, 100),
(3, 'Networks Final Exam', 3, 1, 100),
(4, 'Web Development Exam', 4, 3, 100),
(5, 'Software Engineering Exam', 5, 4, 100),
(6, 'Thermodynamics Exam', 6, 5, 100),
(7, 'Machine Design Exam', 7, 6, 100),
(8, 'Digital Electronics Exam', 8, 7, 100),
(9, 'Microprocessors Exam', 9, 8, 100),
(10, 'Advanced SQL Exam', 10, 1, 100);

-- 8. Results (sample examination records)
INSERT INTO results VALUES
(1, 1, 1, 85),
(2, 1, 2, 90),
(3, 1, 3, 78),
(4, 2, 1, 72),
(5, 2, 2, 68),
(6, 2, 3, 75),
(7, 3, 4, 55),
(8, 3, 5, 62),
(9, 4, 4, 35),
(10, 4, 5, 38),
(11, 5, 6, 80),
(12, 5, 7, 82),
(13, 6, 1, 92),
(14, 6, 2, 88),
(15, 6, 3, 95),
(16, 7, 1, 45),
(17, 7, 2, 50),
(18, 8, 4, 76),
(19, 8, 5, 81),
(20, 9, 6, 30),
(21, 9, 7, 35),
(22, 10, 8, 88),
(23, 10, 9, 91),
(24, 11, 1, 25),
(25, 11, 2, 30),
(26, 11, 3, 35),
(27, 12, 4, 65),
(28, 12, 5, 70),
(29, 13, 6, 55),
(30, 13, 7, 60),
(31, 14, 8, 42),
(32, 14, 9, 48);