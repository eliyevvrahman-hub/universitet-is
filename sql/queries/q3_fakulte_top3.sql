-- S3. Hər fakültədə ÜOMG üzrə ilk üç yer (pəncərə funksiyası)
WITH ranked AS (
    SELECT faculty_code, first_name || ' ' || last_name AS student, admission_year, gpa,
           DENSE_RANK() OVER (PARTITION BY faculty_code ORDER BY gpa DESC) AS place
    FROM mv_student_gpa
)
SELECT * FROM ranked WHERE place <= 3 ORDER BY faculty_code, place;
