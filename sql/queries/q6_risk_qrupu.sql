-- S6. Akademik risk qrupu: 3 və daha çox kəsri olan tələbələrin fakültə üzrə payı
SELECT faculty_name, COUNT(*) AS students,
       COUNT(*) FILTER (WHERE failed_count >= 3) AS at_risk,
       ROUND(100.0 * AVG((failed_count >= 3)::int), 2) AS at_risk_pct,
       ROUND(AVG(gpa) FILTER (WHERE failed_count >= 3), 2) AS at_risk_avg_gpa
FROM mv_student_gpa
GROUP BY faculty_name
ORDER BY at_risk_pct DESC;
