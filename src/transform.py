"""TRANSFORM: təmizləmə, standartlaşdırma və yoxlama."""
import pandas as pd


def az_title(value: str) -> str:
    """Azərbaycan əlifbasına uyğun baş hərf. str.title() "İ/i" və "I/ı" cütlərini səhv çevirir."""
    words = value.replace("İ", "i").replace("I", "ı").lower().split()
    first = {"i": "İ", "ı": "I"}
    return " ".join(first.get(w[0], w[0].upper()) + w[1:] for w in words)


def parse_dates(col: pd.Series) -> pd.Series:
    """İki formatı birləşdirir: 2005-03-14 və 14.03.2005."""
    iso = pd.to_datetime(col, format="%Y-%m-%d", errors="coerce")
    local = pd.to_datetime(col, format="%d.%m.%Y", errors="coerce")
    return iso.fillna(local)


def clean_faculties(df):
    out = df.set_axis(["faculty_code", "faculty_name", "founded_year"], axis=1)
    return out.drop_duplicates("faculty_code"), {}


def clean_teachers(df):
    out = df.rename(columns={
        "muellim_id": "teacher_id", "ad": "first_name", "soyad": "last_name", "vezife": "position",
        "elmi_derece": "degree", "fakulte.kod": "faculty_code", "ise_qebul_ili": "hired_year"})
    cols = ["teacher_id", "first_name", "last_name", "position", "degree", "faculty_code", "hired_year"]
    return out[cols].drop_duplicates("teacher_id"), {}


def clean_subjects(df):
    out = df.set_axis(["subject_code", "subject_name", "faculty_code", "semester_no", "credits"], axis=1)
    return out.drop_duplicates("subject_code"), {}


def clean_students(df):
    q = {"Təkrar sətir silindi": int(df.duplicated("telebe_id").sum())}
    df = df.drop_duplicates("telebe_id").copy()
    for col in ("ad", "soyad"):
        fixed = df[col].map(az_title)
        q[f"Mətn düzəldildi: {col}"] = int((fixed != df[col]).sum())
        df[col] = fixed
    code = df["fakulte_kodu"].str.strip().str.upper()
    q["Fakültə kodu standartlaşdırıldı"] = int((code != df["fakulte_kodu"]).sum())
    df["fakulte_kodu"] = code
    gender = df["cins"].str.strip().str.lower().map({"k": "K", "kişi": "K", "q": "Q", "qadın": "Q"})
    q["Cins kodu standartlaşdırıldı"] = int((gender != df["cins"]).sum())
    df["cins"] = gender
    q["Tarix formatı çevrildi"] = int(df["dogum_tarixi"].str.contains(".", regex=False).sum())
    df["dogum_tarixi"] = parse_dates(df["dogum_tarixi"]).dt.date
    q["E-poçt boşdur (NULL saxlanıldı)"] = int(df["email"].isna().sum())
    out = df.set_axis(["student_id", "first_name", "last_name", "gender", "birth_date", "faculty_code",
                       "admission_year", "study_form", "email"], axis=1)
    return out, q


def clean_grades(df, valid_students, valid_subjects):
    """Qaytarır: (təmiz sətirlər, keyfiyyət göstəriciləri, rədd edilmiş sətirlər)."""
    raw = df.copy()
    q = {}
    code = df["fenn_kodu"].str.strip().str.upper()
    q["Fənn kodu standartlaşdırıldı"] = int((code != df["fenn_kodu"]).sum())
    df = df.assign(fenn_kodu=code, telebe_id=df["telebe_id"].str.strip())
    q["Onluq vergül nöqtəyə çevrildi"] = int(df["imtahan_bali"].str.contains(",", na=False).sum())
    for col in ("semestr_bali", "imtahan_bali", "qaib_faizi", "cehd"):
        df[col] = pd.to_numeric(df[col].str.replace(",", ".", regex=False), errors="coerce")

    key = ["telebe_id", "fenn_kodu", "tedris_ili"]
    dup = df.duplicated(key + ["cehd"])
    q["Təkrar sətir silindi"] = int(dup.sum())
    df = df[~dup]

    # Hər sətrə ilk uyğun gələn rədd səbəbi verilir
    reason = pd.Series(pd.NA, index=df.index, dtype="object")
    checks = [
        ("Tələbə bazada yoxdur", ~df["telebe_id"].isin(valid_students)),
        ("Fənn bazada yoxdur", ~df["fenn_kodu"].isin(valid_subjects)),
        ("Bal boşdur", df["semestr_bali"].isna() | df["imtahan_bali"].isna()),
        ("Bal 0–50 aralığından kənardır",
         ~df["semestr_bali"].between(0, 50) | ~df["imtahan_bali"].between(0, 50)),
    ]
    for name, mask in checks:
        reason = reason.mask(reason.isna() & mask, name)
    bad = reason.notna()
    rejected = raw.loc[df.index[bad]].assign(reason=reason[bad])
    for name, n in rejected["reason"].value_counts().items():
        q[f"Rədd edildi: {name}"] = int(n)
    df = df[~bad].copy()

    # Qaib faizi köməkçi göstəricidir: boş dəyər fənnin medianı ilə doldurulur
    q["Qaib faizi median ilə dolduruldu"] = int(df["qaib_faizi"].isna().sum())
    med = df.groupby("fenn_kodu")["qaib_faizi"].transform("median")
    df["qaib_faizi"] = df["qaib_faizi"].fillna(med).fillna(0).round(1)

    # Eyni faylda bir neçə cəhd varsa, sonuncusu saxlanılır
    df = df.sort_values("cehd").drop_duplicates(key, keep="last")
    df["cehd"] = df["cehd"].fillna(1).astype(int)
    out = df.rename(columns={
        "telebe_id": "student_id", "fenn_kodu": "subject_code", "muellim_id": "teacher_id",
        "tedris_ili": "academic_year", "semestr_bali": "semester_score", "imtahan_bali": "exam_score",
        "qaib_faizi": "absence_pct", "cehd": "attempt"}).drop(columns="semestr")
    return out, q, rejected
