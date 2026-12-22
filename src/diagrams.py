"""Hesabat üçün iki sxem: ER diaqramı və ETL axını."""
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Rectangle

from src.config import ROOT

BLUE = "#1f5fa8"
TABLES = {  # ad: (x, yuxarı y, sütunlar)
    "faculties": (0.2, 9.6, ["PK faculty_code", "faculty_name", "founded_year"]),
    "teachers": (0.2, 5.6, ["PK teacher_id", "first_name, last_name", "position, degree", "FK faculty_code", "hired_year"]),
    "students": (4.4, 9.6, ["PK student_id", "first_name, last_name", "gender, birth_date", "FK faculty_code",
                            "admission_year", "study_form, email"]),
    "subjects": (4.4, 4.3, ["PK subject_code", "subject_name", "FK faculty_code", "semester_no", "credits"]),
    "course_offerings": (8.6, 4.3, ["PK offering_id", "FK subject_code", "academic_year", "FK teacher_id"]),
    "grades": (8.6, 9.6, ["PK, FK student_id", "PK, FK offering_id", "semester_score", "exam_score",
                          "absence_pct, attempt", "total_score*, letter*", "passed*, updated_at"]),
}
W, H = 3.0, 0.46


def er():
    fig, ax = plt.subplots(figsize=(8, 6.6))
    for name, (x, y, cols) in TABLES.items():
        ax.add_patch(Rectangle((x, y - H), W, H, fc=BLUE, ec=BLUE))
        ax.text(x + W / 2, y - H / 2, name, color="white", weight="bold", ha="center", va="center", fontsize=10)
        ax.add_patch(Rectangle((x, y - H * (len(cols) + 1)), W, H * len(cols), fc="white", ec=BLUE))
        for i, c in enumerate(cols):
            ax.text(x + .12, y - H * (i + 1.5), c, va="center", fontsize=8.6,
                    weight="bold" if c.startswith("PK") else "normal", color=BLUE if "FK" in c else "black")

    def link(points, one, many):
        ax.plot(*zip(*points), color="#444", lw=1.3)
        ax.text(*one, "1", fontsize=9); ax.text(*many, "N", fontsize=9)

    link([(3.2, 9.0), (4.4, 9.0)], (3.27, 9.07), (4.2, 9.07))
    link([(1.7, 7.76), (1.7, 5.6)], (1.78, 7.5), (1.78, 5.7))
    link([(3.2, 8.0), (3.8, 8.0), (3.8, 3.4), (4.4, 3.4)], (3.27, 8.07), (4.2, 3.47))
    link([(7.4, 9.0), (8.6, 9.0)], (7.47, 9.07), (8.4, 9.07))
    link([(7.4, 3.4), (8.6, 3.4)], (7.47, 3.47), (8.4, 3.47))
    link([(10.1, 4.3), (10.1, 5.92)], (10.18, 4.4), (10.18, 5.62))
    link([(1.7, 2.84), (1.7, 1.0), (10.1, 1.0), (10.1, 2.0)], (1.78, 2.55), (10.18, 1.72))
    ax.text(0.2, .45, "* PostgreSQL tərəfindən avtomatik hesablanan (GENERATED) sütunlar", fontsize=8.5, color="#555")
    ax.set(xlim=(0, 11.8), ylim=(.2, 9.8)); ax.axis("off")
    fig.tight_layout(); fig.savefig(ROOT / "docs" / "er_diaqram.png", dpi=170); plt.close(fig)


def flow():
    fig, ax = plt.subplots(figsize=(8, 3.9))
    boxes = [
        (0.1, "MƏNBƏLƏR", "CSV: fakültə,\ntələbə, qiymət\nJSON: müəllim\nXLSX: fənn"),
        (2.6, "EXTRACT", "SHA-256 ilə\ndəyişiklik\nyoxlaması,\nPandas oxunuşu"),
        (5.1, "TRANSFORM", "təkrarların silinməsi,\nstandartlaşdırma,\nyoxlama"),
        (7.6, "LOAD", "COPY + UPSERT,\nbir tranzaksiya"),
        (10.1, "PostgreSQL", "3NF cədvəllər,\ngörünüşlər"),
    ]
    for x, title, body in boxes:
        ax.add_patch(FancyBboxPatch((x, 2.6), 2.0, 2.3, boxstyle="round,pad=0.04", fc="#eef4fb", ec=BLUE))
        ax.text(x + 1, 4.55, title, ha="center", weight="bold", color=BLUE, fontsize=9.5)
        ax.text(x + 1, 3.45, body, ha="center", va="center", fontsize=8)
    arrow = {"arrowstyle": "-|>", "color": "#444", "lw": 1.4}
    for x in (2.1, 4.6, 7.1, 9.6):
        ax.annotate("", (x + .47, 3.75), (x + .03, 3.75), arrowprops=arrow)
    for x, title in ((5.1, "rejected_rows,\netl_quality"), (10.1, "SQL, NumPy,\npivot, qrafiklər")):
        ax.add_patch(FancyBboxPatch((x, .5), 2.0, 1.0, boxstyle="round,pad=0.04", fc="white", ec="#888"))
        ax.text(x + 1, 1.0, title, ha="center", va="center", fontsize=8.5)
        ax.annotate("", (x + 1, 1.56), (x + 1, 2.54), arrowprops=arrow)
    ax.set(xlim=(0, 12.2), ylim=(.3, 5.1)); ax.axis("off")
    fig.tight_layout(); fig.savefig(ROOT / "docs" / "etl_axini.png", dpi=170); plt.close(fig)


if __name__ == "__main__":
    er()
    flow()
