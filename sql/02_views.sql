-- Bütün analitik sorğuların istifadə etdiyi düz (denormallaşdırılmış) görünüş
CREATE OR REPLACE VIEW v_grades AS
SELECT g.student_id, s.first_name, s.last_name, s.gender, s.study_form, s.admission_year,
       s.faculty_code, f.faculty_name, o.academic_year, o.subject_code, sb.subject_name,
       sb.semester_no, (sb.semester_no + 1) / 2 AS study_year, sb.credits, o.teacher_id,
       g.semester_score, g.exam_score, g.total_score, g.absence_pct, g.letter, g.passed, g.attempt
FROM grades g
JOIN students s          USING (student_id)
JOIN faculties f         ON f.faculty_code = s.faculty_code
JOIN course_offerings o  USING (offering_id)
JOIN subjects sb         ON sb.subject_code = o.subject_code;

-- ÜOMG = SUM(yekun bal * kredit) / SUM(kredit)
CREATE MATERIALIZED VIEW IF NOT EXISTS mv_student_gpa AS
SELECT student_id, first_name, last_name, faculty_code, faculty_name, admission_year,
       COUNT(*)                                             AS subject_count,
       ROUND(AVG(total_score), 2)                           AS avg_score,
       ROUND(SUM(total_score * credits) / SUM(credits), 2)  AS gpa,
       COUNT(*) FILTER (WHERE NOT passed)                   AS failed_count,
       COALESCE(SUM(credits) FILTER (WHERE passed), 0)      AS earned_credits
FROM v_grades
GROUP BY student_id, first_name, last_name, faculty_code, faculty_name, admission_year;
CREATE UNIQUE INDEX IF NOT EXISTS ux_mv_student_gpa ON mv_student_gpa (student_id);
