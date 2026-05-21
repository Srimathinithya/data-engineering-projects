-- Cleanup existing tables/views
DROP VIEW IF EXISTS v_absenteeism_by_department;
DROP VIEW IF EXISTS v_attendance_trends;
DROP TABLE IF EXISTS fact_attendance;
DROP TABLE IF EXISTS dim_student;
DROP TABLE IF EXISTS dim_course;
DROP TABLE IF EXISTS dim_date;

-- 1. Date Dimension Table
CREATE TABLE dim_date (
    date_key INT PRIMARY KEY, -- YYYYMMDD
    date DATE NOT NULL,
    day_name VARCHAR(10) NOT NULL,
    day_of_month INT NOT NULL,
    month_name VARCHAR(10) NOT NULL,
    quarter INT NOT NULL,
    year INT NOT NULL,
    is_weekend BOOLEAN NOT NULL
);

-- 2. Student Dimension Table
CREATE TABLE dim_student (
    student_key INT PRIMARY KEY, -- Student ID
    name VARCHAR(255) NOT NULL,
    email VARCHAR(255),
    department VARCHAR(100) NOT NULL,
    enrollment_year INT
);

-- 3. Course/Class Dimension Table
CREATE TABLE dim_course (
    course_key VARCHAR(50) PRIMARY KEY, -- Course Code
    course_name VARCHAR(255) NOT NULL,
    credits INT NOT NULL,
    department VARCHAR(100) NOT NULL
);

-- 4. Attendance Fact Table (Partitioned by date key)
CREATE TABLE fact_attendance (
    fact_id SERIAL,
    student_key INT REFERENCES dim_student(student_key),
    course_key VARCHAR(50) REFERENCES dim_course(course_key),
    date_key INT REFERENCES dim_date(date_key),
    status VARCHAR(10) CHECK (status IN ('PRESENT', 'ABSENT', 'LATE')),
    check_in_time TIMESTAMP,
    device_id VARCHAR(50),
    PRIMARY KEY (fact_id, date_key)
) PARTITION BY RANGE (date_key);

-- Create a sample partition for testing (e.g. May 2026 data range)
CREATE TABLE fact_attendance_y2026m05 PARTITION OF fact_attendance
    FOR VALUES FROM (20260501) TO (20260601);

-- Standard fallback catch-all partition
CREATE TABLE fact_attendance_default PARTITION OF fact_attendance DEFAULT;

-- 5. Analytical Reporting View: Absenteeism Rate by Department
CREATE VIEW v_absenteeism_by_department AS
SELECT 
    s.department,
    COUNT(CASE WHEN f.status = 'ABSENT' THEN 1 END) AS total_absences,
    COUNT(f.fact_id) AS total_records,
    ROUND(
        (COUNT(CASE WHEN f.status = 'ABSENT' THEN 1 END) * 100.0) / COUNT(f.fact_id), 
        2
    ) AS absenteeism_rate_percentage
FROM fact_attendance f
JOIN dim_student s ON f.student_key = s.student_key
GROUP BY s.department;

-- 6. Analytical Reporting View: Daily Attendance Trends
CREATE VIEW v_attendance_trends AS
SELECT 
    d.date,
    COUNT(CASE WHEN f.status = 'PRESENT' OR f.status = 'LATE' THEN 1 END) AS attended_count,
    COUNT(f.fact_id) AS total_students_scheduled,
    ROUND(
        (COUNT(CASE WHEN f.status = 'PRESENT' OR f.status = 'LATE' THEN 1 END) * 100.0) / COUNT(f.fact_id), 
        2
    ) AS attendance_rate_percentage
FROM fact_attendance f
JOIN dim_date d ON f.date_key = d.date_key
GROUP BY d.date
ORDER BY d.date;
