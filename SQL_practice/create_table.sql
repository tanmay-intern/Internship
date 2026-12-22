-- SQL Practice
-- Step 3: Create Tables

-- 1. Departments
CREATE TABLE departments (
    department_id INT PRIMARY KEY,
    department_name VARCHAR(100) NOT NULL UNIQUE
);

-- 2. Students
CREATE TABLE students (
    student_id INT PRIMARY KEY,
    student_name VARCHAR(100) NOT NULL,
    city VARCHAR(50) NOT NULL,
    date_of_birth DATE NOT NULL,
    admission_year INT NOT NULL CHECK (admission_year >= 2000),
    department_id INT NOT NULL,
    CONSTRAINT fk_students_department
        FOREIGN KEY (department_id)
        REFERENCES departments(department_id)
);

-- 3. Courses
CREATE TABLE courses (
    course_id INT PRIMARY KEY,
    course_name VARCHAR(100) NOT NULL UNIQUE,
    department_id INT NOT NULL,
    CONSTRAINT fk_courses_department
        FOREIGN KEY (department_id)
        REFERENCES departments(department_id)
);

-- 4. Subjects
CREATE TABLE subjects (
    subject_id INT PRIMARY KEY,
    subject_name VARCHAR(100) NOT NULL,
    course_id INT NOT NULL,
    CONSTRAINT fk_subjects_course
        FOREIGN KEY (course_id)
        REFERENCES courses(course_id),
    CONSTRAINT uq_subject_course
        UNIQUE (subject_name, course_id)
);

-- 5. Faculty
CREATE TABLE faculty (
    faculty_id INT PRIMARY KEY,
    faculty_name VARCHAR(100) NOT NULL,
    salary NUMERIC(10,2) NOT NULL CHECK (salary > 0),
    department_id INT NOT NULL,
    CONSTRAINT fk_faculty_department
        FOREIGN KEY (department_id)
        REFERENCES departments(department_id)
);

-- 6. Enrollments
CREATE TABLE enrollments (
    enrollment_id INT PRIMARY KEY,
    student_id INT NOT NULL,
    course_id INT NOT NULL,
    enrollment_date DATE NOT NULL,
    CONSTRAINT fk_enrollments_student
        FOREIGN KEY (student_id)
        REFERENCES students(student_id),
    CONSTRAINT fk_enrollments_course
        FOREIGN KEY (course_id)
        REFERENCES courses(course_id),
    CONSTRAINT uq_student_course
        UNIQUE (student_id, course_id)
);

-- 7. Exams
CREATE TABLE exams (
    exam_id INT PRIMARY KEY,
    exam_name VARCHAR(100) NOT NULL,
    subject_id INT NOT NULL,
    faculty_id INT NOT NULL,
    max_marks INT NOT NULL CHECK (max_marks > 0),
    CONSTRAINT fk_exams_subject
        FOREIGN KEY (subject_id)
        REFERENCES subjects(subject_id),
    CONSTRAINT fk_exams_faculty
        FOREIGN KEY (faculty_id)
        REFERENCES faculty(faculty_id)
);

-- 8. Results
CREATE TABLE results (
    result_id INT PRIMARY KEY,
    student_id INT NOT NULL,
    exam_id INT NOT NULL,
    marks_obtained NUMERIC(5,2) NOT NULL CHECK (marks_obtained >= 0),
    CONSTRAINT fk_results_student
        FOREIGN KEY (student_id)
        REFERENCES students(student_id),
    CONSTRAINT fk_results_exam
        FOREIGN KEY (exam_id)
        REFERENCES exams(exam_id),
    CONSTRAINT uq_student_exam
        UNIQUE (student_id, exam_id)
);