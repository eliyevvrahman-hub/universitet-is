-- S4. Kəsr faizi ən yüksək olan 10 fənn (ən azı 50 qiymət)
SELECT subject_code, subject_name, COUNT(*) AS grades,
       ROUND(AVG(total_score), 2)                    AS avg_score,
       COUNT(*) FILTER (WHERE NOT passed)            AS failed,
       ROUND(100.0 * AVG((NOT passed)::int), 2)      AS fail_rate_pct
FROM v_grades
GROUP BY subject_code, subject_name
HAVING COUNT(*) >= 50
ORDER BY fail_rate_pct DESC, avg_score
LIMIT 10;
