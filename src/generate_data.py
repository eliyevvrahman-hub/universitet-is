"""Sintetik universitet dataseti yaradır (CSV, JSON, XLSX).

Bütün şəxslər uydurmadır. Real sistemlərdə rast gəlinən keyfiyyət problemləri
(təkrar sətirlər, boş xanalar, səhv ballar, fərqli tarix formatları) datasetə
qəsdən əlavə olunur ki, təmizləmə mərhələsi yoxlanıla bilsin.
"""
import json

import numpy as np
import pandas as pd

from src.config import RAW_DIR, UPDATES_DIR

SEED = 42
STUDENTS_PER_FACULTY_COHORT = 50
COHORTS = [2022, 2023, 2024, 2025]
LAST_YEAR = 2025  # son tamamlanmış tədris ili: 2025/2026

FACULTIES = [
    ("ITK", "İnformasiya texnologiyaları və kibertəhlükəsizlik", 2001, 0.35),
    ("ENE", "Energetika və avtomatika", 1975, -0.20),
    ("MEX", "Mexanika və maşınqayırma", 1975, -0.45),
    ("INS", "İnşaat mühəndisliyi", 1980, -0.10),
    ("IQT", "İqtisadiyyat və menecment", 1992, 0.20),
    ("KIM", "Kimya texnologiyası və ekologiya", 1985, 0.05),
]

# Hər fakültə üçün 24 fənn: semestr başına 3
SUBJECTS = {
    "ITK": """Proqramlaşdırmanın əsasları|Diskret riyaziyyat|İnformatikaya giriş
Obyektyönlü proqramlaşdırma|Kompüter arxitekturası|Xətti cəbr
Verilənlər strukturları və alqoritmlər|Əməliyyat sistemləri|Ehtimal nəzəriyyəsi
Verilənlər bazası sistemləri|Kompüter şəbəkələri|Python ilə proqramlaşdırma
Veb proqramlaşdırma|Kriptoqrafiyanın əsasları|Proqram mühəndisliyi
Şəbəkə təhlükəsizliyi|Data mühəndisliyi|Süni intellektin əsasları
Maşın öyrənməsi|Bulud texnologiyaları|Etik hakinq
İnsidentlərin idarə edilməsi|Böyük verilənlərin analizi|Rəqəmsal kriminalistika""",
    "ENE": """Mühəndis qrafikası|Elektrotexnikanın əsasları|Ümumi fizika
Elektrik dövrələri nəzəriyyəsi|Elektrotexniki materiallar|Tətbiqi riyaziyyat
Elektrik maşınları|Elektronikanın əsasları|Elektrik ölçmələri
Avtomatik idarəetmə nəzəriyyəsi|Güc elektronikası|Mikroprosessor sistemləri
Elektrik stansiyaları|Elektrik şəbəkələri|Sensorlar və ölçmə vasitələri
Rele mühafizəsi|Sənaye kontrollerləri|Elektrik intiqalı
Bərpa olunan enerji mənbələri|SCADA sistemləri|Yüksək gərginlik texnikası
Enerji səmərəliliyi|Robototexnika|Enerji sistemlərinin rejimləri""",
    "MEX": """Texniki rəsmxətt|Mexanikanın fizikası|Materialşünaslıq
Nəzəri mexanika|Konstruksiya materialları|Mühəndis riyaziyyatı
Materiallar müqaviməti|Maşın və mexanizmlər nəzəriyyəsi|Metrologiya
Maşın hissələri|Hidravlika|İstilik texnikası
Metalkəsən dəzgahlar|CAD sistemləri|Qaynaq texnologiyası
Maşınqayırma texnologiyası|Rəqəmli idarəetmə dəzgahları|Pnevmatik sistemlər
Avtomobil mühərrikləri|Texnoloji avadanlıqlar|CAM sistemləri
İstehsalın təşkili|Maşınların etibarlılığı|Mexatronika""",
    "INS": """Tərtibi həndəsə|Tikinti fizikası|Geodeziya
İnşaat materialları|Mühəndis geologiyası|Ali riyaziyyatın tətbiqləri
İnşaat mexanikası|Memarlığın əsasları|Qrunt mexanikası
Dəmir-beton konstruksiyalar|Metal konstruksiyalar|Su təchizatı
Özüllər və bünövrələr|Tikinti istehsalının texnologiyası|Tikinti maşınları
BIM texnologiyaları|Yolların layihələndirilməsi|Ağac konstruksiyalar
Seysmik davamlılıq|Tikintinin iqtisadiyyatı|Körpülər və tunellər
Tikintinin idarə edilməsi|Binaların rekonstruksiyası|Tikintidə keyfiyyətə nəzarət""",
    "IQT": """Mikroiqtisadiyyat|İqtisadi riyaziyyat|Menecmentin əsasları
Makroiqtisadiyyat|Statistika|Mühasibat uçotu
Ekonometrika|Maliyyə|Marketinq
Bank işi|İnsan resurslarının idarə edilməsi|Vergi sistemi
Korporativ maliyyə|Beynəlxalq iqtisadiyyat|Biznesin planlaşdırılması
Audit|Layihələrin idarə edilməsi|Rəqəmsal marketinq
İnvestisiya təhlili|Strateji menecment|Logistika
Risklərin idarə edilməsi|Biznes analitika|Sahibkarlıq""",
    "KIM": """Ümumi kimya|Kimyaçılar üçün riyaziyyat|Laboratoriya texnikası
Qeyri-üzvi kimya|Molekulyar fizika|Ekologiyanın əsasları
Üzvi kimya|Analitik kimya|Hidrologiya
Fiziki kimya|Kolloid kimya|Ətraf mühitin monitorinqi
Kimya texnologiyasının prosesləri|Polimerlər kimyası|Tullantıların idarə edilməsi
Neft-kimya texnologiyası|Kimyəvi reaktorlar|Suyun təmizlənməsi
Katalitik proseslər|Ekoloji ekspertiza|Biotexnologiya
Sənaye ekologiyası|Yaşıl kimya|Kimya müəssisələrinin layihələndirilməsi""",
}
COMMON = [
    "Azərbaycan tarixi", "Xarici dil I", "Xarici dil II", "Azərbaycan dili və nitq mədəniyyəti",
    "Fəlsəfə", "Mülki müdafiə", "Əməyin mühafizəsi", "Akademik yazı",
]
MALE = "Əli Murad Elvin Rəşad Tural Orxan Kamran Nicat Samir Vüsal Fərid Emin Anar Ramil Cavid İlqar Hüseyn Ayxan İsmayıl Zaur".split()
FEMALE = "Aysel Günel Leyla Nigar Aytac Sevinc Lalə Fidan Nərmin Ülviyyə Səbinə Aynur İlahə Zəhra Türkan Könül Jalə Məryəm Fatimə İradə".split()
ROOTS = "Əliyev Məmmədov Həsənov Hüseynov Quliyev İsmayılov Abbasov Rzayev Kərimov Səfərov Mustafayev Cəfərov İbrahimov Nəbiyev Babayev Orucov Vəliyev Ağayev Qasımov Şirinov".split()
ASCII = str.maketrans("əƏıİöÖüÜçÇşŞğĞ", "eEiIoOuUcCsSgG")


def surname(rng, female):
    return str(rng.choice(ROOTS)) + ("a" if female else "")


def az_upper(s):
    return s.replace("i", "İ").replace("ı", "I").upper()


def make_teachers(rng):
    rows, n = [], 0
    degrees = ["elmlər doktoru", "fəlsəfə doktoru", "elmi dərəcəsi yoxdur"]
    posts = {"elmlər doktoru": "professor", "fəlsəfə doktoru": "dosent",
             "elmi dərəcəsi yoxdur": "müəllim"}
    for code, *_ in FACULTIES:
        for _ in range(15):
            n += 1
            f = bool(rng.random() < 0.5)
            d = str(rng.choice(degrees, p=[0.15, 0.5, 0.35]))
            rows.append({
                "muellim_id": f"T{n:03d}",
                "ad": str(rng.choice(FEMALE if f else MALE)),
                "soyad": surname(rng, f),
                "vezife": posts[d], "elmi_derece": d,
                "fakulte": {"kod": code},
                "ise_qebul_ili": int(rng.integers(1990, 2022)),
            })
    return rows


def make_subjects(rng):
    rows = []
    for code, block in SUBJECTS.items():
        for sem, line in enumerate(block.splitlines(), 1):
            for k, (name, cr) in enumerate(zip(line.split("|"), (9, 8, 7)), 1):
                rows.append((f"{code}{sem}0{k}", name, code, sem, cr))
    for sem, name in enumerate(COMMON, 1):
        rows.append((f"UMM{sem}01", name, None, sem, 6))
    return pd.DataFrame(rows, columns=["fenn_kodu", "fenn_adi", "fakulte_kodu", "semestr", "kredit"])


def make_students(rng):
    rows, n = [], 0
    for cohort in COHORTS:
        for code, *_ in FACULTIES:
            for _ in range(STUDENTS_PER_FACULTY_COHORT):
                n += 1
                f = bool(rng.random() < 0.47)
                first, last = str(rng.choice(FEMALE if f else MALE)), surname(rng, f)
                born = pd.Timestamp(cohort - 18, 1, 1) + pd.Timedelta(days=int(rng.integers(0, 365)))
                sid = f"S{n:05d}"
                rows.append({
                    "telebe_id": sid, "ad": first, "soyad": last, "cins": "Q" if f else "K",
                    "dogum_tarixi": born.strftime("%Y-%m-%d"), "fakulte_kodu": code,
                    "qebul_ili": cohort, "tehsil_formasi": str(rng.choice(["əyani", "qiyabi"], p=[0.85, 0.15])),
                    "email": f"{first}.{last}.{n}@telebe.example".translate(ASCII).lower(),
                })
    return pd.DataFrame(rows)


def make_grades(rng, students, subjects, teachers):
    effect = {c: e for c, _, _, e in FACULTIES}
    ability = dict(zip(students.telebe_id, rng.normal(0, 1, len(students))))
    difficulty = dict(zip(subjects.fenn_kodu, rng.normal(0, 0.45, len(subjects))))
    by_fac = {c: [t["muellim_id"] for t in teachers if t["fakulte"]["kod"] == c] for c, *_ in FACULTIES}
    every = [t["muellim_id"] for t in teachers]
    assigned, rows = {}, []
    plan = {c: subjects[(subjects.fakulte_kodu == c) | subjects.fakulte_kodu.isna()].to_dict("records")
            for c, *_ in FACULTIES}
    for st in students.to_dict("records"):
        a = ability[st["telebe_id"]]
        for su in plan[st["fakulte_kodu"]]:
            year = st["qebul_ili"] + (su["semestr"] - 1) // 2
            if year > LAST_YEAR:
                continue
            key = (su["fenn_kodu"], year)
            if key not in assigned:
                assigned[key] = str(rng.choice(by_fac.get(su["fakulte_kodu"], every)))
            level = a + effect[st["fakulte_kodu"]] - difficulty[su["fenn_kodu"]] + 0.12 * (su["semestr"] - 4) / 2
            absent = float(np.clip(rng.gamma(3.0, 2.6) - 1.8 * a, 0, 25))
            sem = np.clip(38 + 4.2 * level - 0.18 * absent + rng.normal(0, 3), 0, 50)
            exam = np.clip(34.5 + 6.5 * level - 0.22 * absent + rng.normal(0, 6), 0, 50)
            rows.append((st["telebe_id"], su["fenn_kodu"], assigned[key], f"{year}/{year + 1}",
                         "payız" if su["semestr"] % 2 else "yaz", round(sem), round(exam), round(absent, 1), 1))
    return pd.DataFrame(rows, columns=["telebe_id", "fenn_kodu", "muellim_id", "tedris_ili", "semestr",
                                       "semestr_bali", "imtahan_bali", "qaib_faizi", "cehd"])


def dirty_students(rng, df):
    df = df.copy()
    idx = lambda p: rng.choice(df.index, int(len(df) * p), replace=False)
    i = idx(0.05); df.loc[i, "ad"] = df.loc[i, "ad"].map(az_upper)
    i = idx(0.05); df.loc[i, "soyad"] = "  " + df.loc[i, "soyad"] + " "
    i = idx(0.12); df.loc[i, "cins"] = df.loc[i, "cins"].map({"Q": "qadın", "K": "Kişi"})
    i = idx(0.20); df.loc[i, "dogum_tarixi"] = pd.to_datetime(df.loc[i, "dogum_tarixi"]).dt.strftime("%d.%m.%Y")
    i = idx(0.04); df.loc[i, "email"] = None
    i = idx(0.06); df.loc[i, "fakulte_kodu"] = df.loc[i, "fakulte_kodu"].str.lower()
    return pd.concat([df, df.sample(18, random_state=SEED)]).sample(frac=1, random_state=SEED)


def dirty_grades(rng, df, seed):
    df = df.copy().astype({"semestr_bali": object, "imtahan_bali": object})
    pick = lambda p: rng.choice(df.index, max(1, int(len(df) * p)), replace=False)
    i = pick(0.02); df.loc[i, "imtahan_bali"] = df.loc[i, "imtahan_bali"].map(lambda v: f"{v},0")
    i = pick(0.02); df.loc[i, "qaib_faizi"] = np.nan
    i = pick(0.008); df.loc[i, "imtahan_bali"] = None
    i = pick(0.004); df.loc[i, "semestr_bali"] = None
    i = pick(0.003); df.loc[i, "imtahan_bali"] = rng.choice([-5, 77, 99, 450], len(i))
    i = pick(0.002); df.loc[i, "telebe_id"] = [f"S9{int(x):04d}" for x in rng.integers(0, 9999, len(i))]
    i = pick(0.03); df.loc[i, "fenn_kodu"] = " " + df.loc[i, "fenn_kodu"].str.lower()
    dup = df.sample(frac=0.015, random_state=seed)
    return pd.concat([df, dup]).sample(frac=1, random_state=seed)


def main():
    rng = np.random.default_rng(SEED)
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    UPDATES_DIR.mkdir(parents=True, exist_ok=True)
    pd.DataFrame([f[:3] for f in FACULTIES], columns=["fakulte_kodu", "fakulte_adi", "yaranma_ili"]
                 ).to_csv(RAW_DIR / "faculties.csv", index=False, encoding="utf-8")
    teachers = make_teachers(rng)
    (RAW_DIR / "teachers.json").write_text(
        json.dumps({"muellimler": teachers}, ensure_ascii=False, indent=1), encoding="utf-8")
    subjects = make_subjects(rng)
    subjects.to_excel(RAW_DIR / "subjects.xlsx", index=False)
    students = make_students(rng)
    grades = make_grades(rng, students, subjects, teachers)
    dirty_students(rng, students).to_csv(RAW_DIR / "students.csv", index=False, encoding="utf-8")
    total = 0
    for k, (year, part) in enumerate(grades.groupby("tedris_ili")):
        out = dirty_grades(rng, part, SEED + k)
        out.to_csv(RAW_DIR / f"grades_{year.replace('/', '_')}.csv", index=False, encoding="utf-8")
        total += len(out)

    # Yeniləmə paketi: son tədris ilində kəsri olanların 70%-nin təkrar imtahan nəticəsi
    last = grades[grades.tedris_ili == f"{LAST_YEAR}/{LAST_YEAR + 1}"]
    fail = last[(last.imtahan_bali < 17) | (last.semestr_bali + last.imtahan_bali < 51)]
    retake = fail.sample(frac=0.7, random_state=SEED).copy()
    retake["imtahan_bali"] = np.clip(
        retake.imtahan_bali + np.round(rng.normal(9, 4, len(retake))), 0, 50).astype(int)
    retake["cehd"] = 2
    retake.to_csv(UPDATES_DIR / "grades_2025_2026_tekrar_imtahan.csv", index=False, encoding="utf-8")
    print(f"Yaradıldı: {len(students)} tələbə, {len(teachers)} müəllim, {len(subjects)} fənn, "
          f"{total} xam qiymət sətri, {len(retake)} təkrar imtahan sətri")


if __name__ == "__main__":
    main()
