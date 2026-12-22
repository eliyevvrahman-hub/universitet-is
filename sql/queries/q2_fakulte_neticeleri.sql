-- S2. Fakültələr üzrə yekun nəticələr
SELECT faculty_name,
       COUNT(DISTINCT student_id)                              AS students,
       COUNT(*)                                                AS grades,
       ROUND(AVG(total_score), 2)                              AS avg_score,
       ROUND(STDDEV_SAMP(total_score), 2)                      AS std_dev,
       ROUND(100.0 * AVG(passed::int), 2)                      AS pass_rate_pct,
       ROUND(100.0 * AVG((letter = 'A')::int), 2)              AS a_share_pct
FROM v_grades
GROUP BY faculty_name
ORDER BY avg_score DESC;
