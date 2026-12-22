"""LOAD: PostgreSQL-ə COPY + UPSERT ilə yükləmə."""
import io
import json

from sqlalchemy import text

from src.config import SQL_DIR


def run_sql_file(conn, name):
    conn.exec_driver_sql((SQL_DIR / name).read_text(encoding="utf-8").replace("%", "%%"))


def copy_to_stage(conn, df, columns):
    """DataFrame-i müvəqqəti "stage" cədvəlinə COPY əmri ilə yazır."""
    buf = io.StringIO()
    df[columns].to_csv(buf, index=False, header=False)
    buf.seek(0)
    cur = conn.connection.cursor()
    cur.copy_expert(f"COPY stage ({', '.join(columns)}) FROM STDIN WITH (FORMAT csv)", buf)


def upsert_dimension(conn, df, table, pk):
    cols = list(df.columns)
    conn.execute(text(f"CREATE TEMP TABLE stage ON COMMIT DROP AS SELECT {', '.join(cols)} FROM {table} LIMIT 0"))
    copy_to_stage(conn, df, cols)
    sets = ", ".join(f"{c} = EXCLUDED.{c}" for c in cols if c != pk)
    conn.execute(text(f"INSERT INTO {table} ({', '.join(cols)}) SELECT {', '.join(cols)} FROM stage "
                      f"ON CONFLICT ({pk}) DO UPDATE SET {sets}"))
    conn.execute(text("DROP TABLE stage"))


def upsert_grades(conn, df):
    """Qiymətləri yükləyir, (əlavə edilən, yenilənən) sətirlərin sayını qaytarır."""
    conn.execute(text("""CREATE TEMP TABLE stage (
        student_id varchar(6), subject_code varchar(6), teacher_id varchar(4), academic_year char(9),
        semester_score numeric(4,1), exam_score numeric(4,1), absence_pct numeric(4,1),
        attempt smallint) ON COMMIT DROP"""))
    copy_to_stage(conn, df, ["student_id", "subject_code", "teacher_id", "academic_year",
                             "semester_score", "exam_score", "absence_pct", "attempt"])
    conn.execute(text("""INSERT INTO course_offerings (subject_code, academic_year, teacher_id)
        SELECT subject_code, academic_year, MIN(teacher_id) FROM stage GROUP BY 1, 2
        ON CONFLICT (subject_code, academic_year) DO UPDATE SET teacher_id = EXCLUDED.teacher_id
        WHERE course_offerings.teacher_id <> EXCLUDED.teacher_id"""))
    # Köhnə cəhd yeni cəhdin üzərinə yazılmır; dəyişməyən sətirlərə toxunulmur
    flags = conn.execute(text("""INSERT INTO grades
            (student_id, offering_id, semester_score, exam_score, absence_pct, attempt)
        SELECT s.student_id, o.offering_id, s.semester_score, s.exam_score, s.absence_pct, s.attempt
        FROM stage s JOIN course_offerings o USING (subject_code, academic_year)
        ON CONFLICT (student_id, offering_id) DO UPDATE SET
            semester_score = EXCLUDED.semester_score, exam_score = EXCLUDED.exam_score,
            absence_pct = EXCLUDED.absence_pct, attempt = EXCLUDED.attempt, updated_at = now()
        WHERE EXCLUDED.attempt >= grades.attempt
          AND (grades.semester_score, grades.exam_score, grades.absence_pct, grades.attempt)
              IS DISTINCT FROM
              (EXCLUDED.semester_score, EXCLUDED.exam_score, EXCLUDED.absence_pct, EXCLUDED.attempt)
        RETURNING (xmax = 0) AS inserted""")).scalars().all()
    conn.execute(text("DROP TABLE stage"))
    return sum(flags), len(flags) - sum(flags)


def save_quality(conn, run_id, file_name, quality, rejected=None):
    rows = [{"r": run_id, "f": file_name, "c": k, "n": v} for k, v in quality.items() if v]
    if rows:
        conn.execute(text("INSERT INTO etl_quality VALUES (:r, :f, :c, :n)"), rows)
    if rejected is not None and len(rejected):
        body = rejected.drop(columns="reason").to_json(orient="records", force_ascii=False)
        conn.execute(
            text("INSERT INTO rejected_rows (run_id, file_name, reason, payload) "
                 "VALUES (:r, :f, :why, CAST(:p AS jsonb))"),
            [{"r": run_id, "f": file_name, "why": w, "p": json.dumps(p, ensure_ascii=False)}
             for w, p in zip(rejected["reason"], json.loads(body))])
