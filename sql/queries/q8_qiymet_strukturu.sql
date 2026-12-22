-- S8. Fakültələr üzrə hərf qiymətlərinin faiz bölgüsü
SELECT faculty_name,
       ROUND(100.0 * AVG((letter = 'A')::int), 1) AS a,
       ROUND(100.0 * AVG((letter = 'B')::int), 1) AS b,
       ROUND(100.0 * AVG((letter = 'C')::int), 1) AS c,
       ROUND(100.0 * AVG((letter = 'D')::int), 1) AS d,
       ROUND(100.0 * AVG((letter = 'E')::int), 1) AS e,
       ROUND(100.0 * AVG((letter = 'F')::int), 1) AS f
FROM v_grades GROUP BY faculty_name ORDER BY faculty_name;
