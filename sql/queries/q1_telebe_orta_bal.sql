-- S1. Tələbələrin orta balı və ÜOMG-si (ən yüksək 10 nəticə)
SELECT student_id, first_name || ' ' || last_name AS student, faculty_code,
       admission_year, avg_score, gpa, earned_credits
FROM mv_student_gpa
ORDER BY gpa DESC, student_id
LIMIT 10;
