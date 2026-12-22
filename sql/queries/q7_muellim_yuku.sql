-- S7. Müəllimlərin tədris yükü və orta nəticə (ən yüklü 10 müəllim)
SELECT t.teacher_id, t.first_name || ' ' || t.last_name AS teacher, t.position,
       COUNT(DISTINCT (v.subject_code, v.academic_year)) AS courses,
       COUNT(*) AS grades, ROUND(AVG(v.total_score), 2) AS avg_score
FROM v_grades v JOIN teachers t USING (teacher_id)
GROUP BY t.teacher_id, teacher, t.position
ORDER BY grades DESC, t.teacher_id
LIMIT 10;
