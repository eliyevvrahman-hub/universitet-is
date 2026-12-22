"""ETL prosesinin idarə edilməsi.

    python -m src.etl                 bir dəfə işə salır
    python -m src.etl --watch 60      hər 60 saniyədən bir yeni faylları yoxlayır

Hər faylın SHA-256 izi bazada saxlanılır, ona görə yalnız yeni və ya dəyişmiş
fayllar emal olunur. Bütün yükləmə bir tranzaksiyadadır: xəta olarsa, heç nə dəyişmir.
"""
import argparse
import sys
import time

from sqlalchemy import text

from src import load, transform
from src.config import RAW_DIR, UPDATES_DIR, ensure_database, get_engine
from src.extract import file_hash, read_source

# Ardıcıllıq vacibdir: əvvəl əsas cədvəllər, sonra onlara istinad edənlər
DIMENSIONS = [
    ("faculties.csv", "faculties", "faculty_code", transform.clean_faculties),
    ("teachers.json", "teachers", "teacher_id", transform.clean_teachers),
    ("subjects.xlsx", "subjects", "subject_code", transform.clean_subjects),
    ("students.csv", "students", "student_id", transform.clean_students),
]


def run_once(engine) -> dict:
    with engine.begin() as conn:
        load.run_sql_file(conn, "01_schema.sql")
        load.run_sql_file(conn, "02_views.sql")
        run_id = conn.execute(text("INSERT INTO etl_runs DEFAULT VALUES RETURNING run_id")).scalar_one()
    stats = {"run_id": run_id, "files": 0, "inserted": 0, "updated": 0}
    try:
        with engine.begin() as conn:
            known = dict(conn.execute(text("SELECT file_name, sha256 FROM etl_files")).all())

            def changed(path):
                digest = file_hash(path)
                return None if known.get(path.name) == digest else digest

            def register(path, digest, n):
                conn.execute(text("""INSERT INTO etl_files VALUES (:f, :h, :n, :r)
                    ON CONFLICT (file_name) DO UPDATE SET sha256 = EXCLUDED.sha256,
                    row_count = EXCLUDED.row_count, run_id = EXCLUDED.run_id"""),
                             {"f": path.name, "h": digest, "n": n, "r": run_id})
                stats["files"] += 1

            for file_name, table, pk, clean in DIMENSIONS:
                path = RAW_DIR / file_name
                if digest := changed(path):
                    raw = read_source(path)
                    df, quality = clean(raw)
                    load.upsert_dimension(conn, df, table, pk)
                    load.save_quality(conn, run_id, file_name, quality)
                    register(path, digest, len(raw))

            students = set(conn.execute(text("SELECT student_id FROM students")).scalars())
            subjects = set(conn.execute(text("SELECT subject_code FROM subjects")).scalars())
            for path in sorted(RAW_DIR.glob("grades_*.csv")) + sorted(UPDATES_DIR.glob("grades_*.csv")):
                if digest := changed(path):
                    raw = read_source(path)
                    df, quality, rejected = transform.clean_grades(raw, students, subjects)
                    ins, upd = load.upsert_grades(conn, df)
                    load.save_quality(conn, run_id, path.name, quality, rejected)
                    register(path, digest, len(raw))
                    stats["inserted"] += ins
                    stats["updated"] += upd

            if stats["files"]:
                conn.execute(text("REFRESH MATERIALIZED VIEW mv_student_gpa"))
            conn.execute(text("""UPDATE etl_runs SET finished_at = clock_timestamp(), status = 'success',
                files_processed = :files, grades_inserted = :inserted, grades_updated = :updated
                WHERE run_id = :run_id"""), stats)
    except Exception as exc:
        with engine.begin() as conn:
            conn.execute(text("UPDATE etl_runs SET finished_at = clock_timestamp(), status = 'failed', "
                              "message = :m WHERE run_id = :r"), {"m": str(exc)[:500], "r": run_id})
        raise
    print("ETL #{run_id}: {files} fayl emal olundu, {inserted} qiymət əlavə edildi, "
          "{updated} qiymət yeniləndi".format(**stats), flush=True)
    return stats


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description="Universitet ETL prosesi")
    parser.add_argument("--watch", type=int, metavar="SANİYƏ", help="fasiləsiz rejim, yoxlama intervalı")
    args = parser.parse_args()
    ensure_database()
    engine = get_engine()
    while True:
        try:
            run_once(engine)
        except Exception as exc:
            if not args.watch:
                raise
            print(f"Xəta, növbəti yoxlamada təkrar cəhd ediləcək: {exc}", file=sys.stderr)
        if not args.watch:
            break
        time.sleep(args.watch)


if __name__ == "__main__":
    main()
