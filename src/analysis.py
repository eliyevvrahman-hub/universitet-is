"""NumPy statistikası, Pandas pivot cədvəlləri və SQL sorğularının icrası."""
import json

import numpy as np
import pandas as pd

from src.config import OUT_DIR, SQL_DIR, get_engine

NUMERIC = ["semester_score", "exam_score", "total_score", "absence_pct"]


def load_grades(engine) -> pd.DataFrame:
    df = pd.read_sql("SELECT * FROM v_grades", engine)
    df[NUMERIC] = df[NUMERIC].astype(float)
    return df


def describe(x: np.ndarray) -> dict:
    """Təsviri statistika yalnız NumPy əməliyyatları ilə."""
    mean, std = np.mean(x), np.std(x, ddof=1)
    q1, med, q3 = np.percentile(x, [25, 50, 75])
    return {"n": int(x.size), "orta": mean, "median": med, "std": std, "variasiya_%": 100 * std / mean,
            "min": np.min(x), "q1": q1, "q3": q3, "max": np.max(x),
            "asimmetriya": np.mean(((x - mean) / np.std(x)) ** 3)}


def bootstrap_ci(x, rng, n=2000):
    """Orta qiymətin 95%-lik etibarlılıq intervalı."""
    means = np.array([rng.choice(x, x.size).mean() for _ in range(n)])
    return np.percentile(means, [2.5, 97.5])


def eta_squared(values, groups):
    """Qrup fərqlərinin ümumi dispersiyadakı payı."""
    grand = values.mean()
    between = sum((groups == g).sum() * (values[groups == g].mean() - grand) ** 2 for g in np.unique(groups))
    return between / ((values - grand) ** 2).sum()


def numpy_stats(df, gpa) -> dict:
    total = df["total_score"].to_numpy()
    rng = np.random.default_rng(42)
    fac = {}
    for name, part in gpa.groupby("faculty_name"):
        x = part["gpa"].to_numpy(dtype=float)
        low, high = bootstrap_ci(x, rng)
        fac[name] = {"telebe": int(x.size), "orta_UOMG": x.mean(), "ci_asagi": low, "ci_yuxari": high}
    g = gpa["gpa"].to_numpy(dtype=float)
    return {
        "tesviri": {c: describe(df[c].to_numpy()) for c in NUMERIC},
        "korrelyasiya": pd.DataFrame(np.corrcoef(df[NUMERIC].to_numpy(), rowvar=False), NUMERIC, NUMERIC).to_dict(),
        "fakulte_UOMG": fac,
        "eta2_fakulte_UOMG": eta_squared(g, gpa["faculty_code"].to_numpy(dtype=str)),
        "eta2_fenn_bal": eta_squared(total, df["subject_code"].to_numpy(dtype=str)),
        "UOMG": describe(g),
    }


def pivots(df) -> dict:
    letters = df.pivot_table(index="faculty_name", columns="letter", values="student_id",
                             aggfunc="count", fill_value=0)
    return {
        "fakulte_x_tedris_ili": df.pivot_table(index="faculty_name", columns="academic_year",
                                               values="total_score", aggfunc="mean", margins=True,
                                               margins_name="Cəmi").round(2),
        "fakulte_x_kurs": df.pivot_table(index="faculty_name", columns="study_year",
                                         values="total_score", aggfunc="mean").round(2),
        "herf_faizi": letters.div(letters.sum(axis=1), axis=0).mul(100).round(1),
        "cins_forma": df.pivot_table(index="gender", columns="study_form", values="total_score",
                                     aggfunc=["mean", "count"]).round(2),
    }


def run_queries(engine) -> dict:
    out = {}
    for path in sorted((SQL_DIR / "queries").glob("q*.sql")):
        sql = path.read_text(encoding="utf-8").replace("%", "%%")
        out[path.stem] = pd.read_sql(sql, engine)
    return out


def main():
    engine = get_engine()
    df = load_grades(engine)
    gpa = pd.read_sql("SELECT * FROM mv_student_gpa", engine)
    for sub in ("sql", "figures"):
        (OUT_DIR / sub).mkdir(parents=True, exist_ok=True)
    stats = numpy_stats(df, gpa)
    (OUT_DIR / "numpy_statistika.json").write_text(
        json.dumps(stats, ensure_ascii=False, indent=2, default=lambda v: float(v)), encoding="utf-8")
    pv = pivots(df)
    with pd.ExcelWriter(OUT_DIR / "pivot_cedveller.xlsx") as xl:
        for name, table in pv.items():
            table.to_excel(xl, sheet_name=name)
    for name, table in run_queries(engine).items():
        table.to_csv(OUT_DIR / "sql" / f"{name}.csv", index=False, encoding="utf-8-sig")
    print(f"Analiz: {len(df)} qiymət, {len(gpa)} tələbə; nəticələr outputs/ qovluğundadır")
    return df, gpa, stats, pv


if __name__ == "__main__":
    main()
