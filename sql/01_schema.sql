-- Universitet informasiya sistemi: cədvəllər (3NF)
CREATE TABLE IF NOT EXISTS faculties (
    faculty_code  VARCHAR(3)   PRIMARY KEY,
    faculty_name  VARCHAR(120) NOT NULL UNIQUE,
    founded_year  SMALLINT     CHECK (founded_year BETWEEN 1900 AND 2100)
);

CREATE TABLE IF NOT EXISTS teachers (
    teacher_id    VARCHAR(4)   PRIMARY KEY,
    first_name    VARCHAR(50)  NOT NULL,
    last_name     VARCHAR(50)  NOT NULL,
    position      VARCHAR(30)  NOT NULL,
    degree        VARCHAR(40)  NOT NULL,
    faculty_code  VARCHAR(3)   NOT NULL REFERENCES faculties,
    hired_year    SMALLINT     NOT NULL
);

CREATE TABLE IF NOT EXISTS subjects (
    subject_code  VARCHAR(6)   PRIMARY KEY,
    subject_name  VARCHAR(120) NOT NULL,
    faculty_code  VARCHAR(3)   REFERENCES faculties,   -- NULL: ümumuniversitet fənni
    semester_no   SMALLINT     NOT NULL CHECK (semester_no BETWEEN 1 AND 8),
    credits       SMALLINT     NOT NULL CHECK (credits > 0)
);

CREATE TABLE IF NOT EXISTS students (
    student_id    VARCHAR(6)   PRIMARY KEY,
    first_name    VARCHAR(50)  NOT NULL,
    last_name     VARCHAR(50)  NOT NULL,
    gender        CHAR(1)      NOT NULL CHECK (gender IN ('K', 'Q')),
    birth_date    DATE         NOT NULL,
    faculty_code  VARCHAR(3)   NOT NULL REFERENCES faculties,
    admission_year SMALLINT    NOT NULL,
    study_form    VARCHAR(10)  NOT NULL CHECK (study_form IN ('əyani', 'qiyabi')),
    email         VARCHAR(120) UNIQUE
);

-- Fənnin konkret tədris ilində konkret müəllim tərəfindən tədrisi
CREATE TABLE IF NOT EXISTS course_offerings (
    offering_id   INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    subject_code  VARCHAR(6)   NOT NULL REFERENCES subjects,
    academic_year CHAR(9)      NOT NULL CHECK (academic_year ~ '^\d{4}/\d{4}$'),
    teacher_id    VARCHAR(4)   NOT NULL REFERENCES teachers,
    UNIQUE (subject_code, academic_year)
);

CREATE TABLE IF NOT EXISTS grades (
    student_id     VARCHAR(6)   NOT NULL REFERENCES students,
    offering_id    INTEGER      NOT NULL REFERENCES course_offerings,
    semester_score NUMERIC(4,1) NOT NULL CHECK (semester_score BETWEEN 0 AND 50),
    exam_score     NUMERIC(4,1) NOT NULL CHECK (exam_score BETWEEN 0 AND 50),
    absence_pct    NUMERIC(4,1) NOT NULL CHECK (absence_pct BETWEEN 0 AND 100),
    attempt        SMALLINT     NOT NULL DEFAULT 1,
    total_score    NUMERIC(5,1) GENERATED ALWAYS AS (semester_score + exam_score) STORED,
    passed         BOOLEAN      GENERATED ALWAYS AS
                   (exam_score >= 17 AND semester_score + exam_score >= 51) STORED,
    letter         CHAR(1)      GENERATED ALWAYS AS (CASE
                       WHEN exam_score < 17 OR semester_score + exam_score < 51 THEN 'F'
                       WHEN semester_score + exam_score < 61 THEN 'E'
                       WHEN semester_score + exam_score < 71 THEN 'D'
                       WHEN semester_score + exam_score < 81 THEN 'C'
                       WHEN semester_score + exam_score < 91 THEN 'B'
                       ELSE 'A' END) STORED,
    updated_at     TIMESTAMPTZ  NOT NULL DEFAULT now(),
    PRIMARY KEY (student_id, offering_id)
);
CREATE INDEX IF NOT EXISTS ix_grades_offering  ON grades (offering_id);
CREATE INDEX IF NOT EXISTS ix_students_faculty ON students (faculty_code);

-- ETL prosesinin jurnalı
CREATE TABLE IF NOT EXISTS etl_runs (
    run_id      INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    started_at  TIMESTAMPTZ NOT NULL DEFAULT now(),
    finished_at TIMESTAMPTZ,
    status      VARCHAR(10) NOT NULL DEFAULT 'running',
    files_processed INTEGER NOT NULL DEFAULT 0,
    grades_inserted INTEGER NOT NULL DEFAULT 0,
    grades_updated  INTEGER NOT NULL DEFAULT 0,
    message     TEXT
);
CREATE TABLE IF NOT EXISTS etl_files (
    file_name   VARCHAR(200) PRIMARY KEY,
    sha256      CHAR(64)     NOT NULL,
    row_count   INTEGER      NOT NULL,
    run_id      INTEGER      NOT NULL REFERENCES etl_runs
);
CREATE TABLE IF NOT EXISTS etl_quality (
    run_id      INTEGER      NOT NULL REFERENCES etl_runs,
    file_name   VARCHAR(200) NOT NULL,
    check_name  VARCHAR(80)  NOT NULL,
    row_count   INTEGER      NOT NULL,
    PRIMARY KEY (run_id, file_name, check_name)
);
CREATE TABLE IF NOT EXISTS rejected_rows (
    id          BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    run_id      INTEGER      NOT NULL REFERENCES etl_runs,
    file_name   VARCHAR(200) NOT NULL,
    reason      VARCHAR(80)  NOT NULL,
    payload     JSONB        NOT NULL
);
