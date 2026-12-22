-- S5. Tədris illəri üzrə dinamika, əvvəlki illə fərq (LAG)
WITH yearly AS (
    SELECT academic_year, COUNT(*) AS grades, AVG(total_score) AS avg_score,
           100.0 * AVG(passed::int) AS pass_rate
    FROM v_grades GROUP BY academic_year
)
SELECT academic_year, grades, ROUND(avg_score, 2) AS avg_score,
       ROUND(avg_score - LAG(avg_score) OVER (ORDER BY academic_year), 2) AS diff_prev,
       ROUND(pass_rate, 2) AS pass_rate_pct
FROM yearly ORDER BY academic_year;
