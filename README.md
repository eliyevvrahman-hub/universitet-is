# Universitet informasiya sistemi

Tələbə, müəllim, fakültə, fənn və qiymət məlumatlarını müxtəlif formatlı fayllardan toplayan, təmizləyən, PostgreSQL-ə yükləyən və təhlil edən ETL layihəsi.

**Fənn:** Praktikum: Python ilə data mühəndisliyi
**Müəllif:** Dinar Quluzadə

![ETL axını](docs/etl_axini.png)

## Dataset

Dataset sintetikdir: bütün şəxslər uydurmadır, nəticələr real universitetə aid deyil. Məlumatlar `src/generate_data.py` ilə sabit təsadüfi ədəd toxumu (`SEED = 42`) əsasında yaradılıb və real sistemlərə xas səhvlər qəsdən əlavə olunub.

| Fayl | Format | Sətir | Məzmun |
|---|---|---:|---|
| `data/raw/faculties.csv` | CSV | 6 | fakültələr |
| `data/raw/teachers.json` | JSON | 90 | müəllimlər |
| `data/raw/subjects.xlsx` | Excel | 152 | fənlər, kreditlər |
| `data/raw/students.csv` | CSV | 1 218 | tələbələr (18 təkrar sətirlə) |
| `data/raw/grades_*.csv` | 4 CSV | 24 360 | 2022/2023 – 2025/2026 qiymətləri |
| `data/updates/grades_2025_2026_tekrar_imtahan.csv` | CSV | 671 | təkrar imtahan nəticələri |

## Quraşdırma

Tələblər: Python 3.11+, PostgreSQL 14+.

```bash
python -m venv .venv
.venv\Scripts\activate            # Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt
copy .env.example .env            # Linux/macOS: cp .env.example .env
```

`.env` faylında PostgreSQL parolunuzu yazın. `universitet` bazası və cədvəllər avtomatik yaradılır.

## İşə salma

```bash
python run_all.py                 # baza, ETL, analiz və qrafiklər
python -m src.etl                 # yalnız ETL
python -m src.etl --watch 60      # hər 60 saniyədən bir yeni faylları yoxlayır
python -m pytest                  # testlər
python run_all.py --generate      # dataseti yenidən yaradır
```

Avtomatik yenilənməni cədvəl üzrə qurmaq üçün:

```bash
# Linux cron, hər gecə 02:00
0 2 * * * cd /yol/universitet-is && .venv/bin/python -m src.etl
```

```bat
:: Windows Task Scheduler
schtasks /Create /SC DAILY /ST 02:00 /TN UniversitetETL /TR "cmd /c cd /d C:\universitet-is && .venv\Scripts\python -m src.etl"
```

### Yenilənməni yoxlamaq

1. `data/updates/` qovluğundakı faylı müvəqqəti başqa yerə köçürün, boş bazada `python -m src.etl` işə salın: 23 603 qiymət əlavə olunur.
2. Faylı geri qaytarıb əmri təkrarlayın: yalnız həmin fayl emal olunur, 10 qiymət əlavə edilir, 661 qiymət yenilənir.
3. Əmri bir daha işə salın: dəyişiklik olmadığı üçün 0 fayl emal olunur.

## Verilənlər bazası

![ER diaqramı](docs/er_diaqram.png)

- `v_grades`: bütün cədvəlləri birləşdirən görünüş
- `mv_student_gpa`: tələbə üzrə orta bal, ÜOMG və kəsr sayı (materiallaşdırılmış görünüş)
- `etl_runs`, `etl_files`, `etl_quality`, `rejected_rows`: ETL jurnalı və keyfiyyət nəzarəti

Qiymətləndirmə qaydası: yekun bal = semestr (0–50) + imtahan (0–50). Keçid üçün imtahandan ən azı 17, yekunda ən azı 51 bal lazımdır. A: 91–100, B: 81–90, C: 71–80, D: 61–70, E: 51–60, F: kəsr.

## Struktur

```
data/raw, data/updates    mənbə fayllar
sql/                      sxem, görünüşlər və queries/ (8 analitik sorğu)
src/generate_data.py      datasetin yaradılması
src/extract.py            CSV, JSON, XLSX oxunuşu
src/transform.py          təmizləmə və yoxlama
src/load.py               COPY + UPSERT
src/etl.py                prosesin idarə edilməsi
src/analysis.py           NumPy statistikası, pivot cədvəllər, SQL icrası
src/charts.py             6 qrafik
src/diagrams.py           ER və ETL sxemləri
tests/                    vahid testləri
outputs/                  nəticələr (figures/, sql/, pivot_cedveller.xlsx)
docs/                     sxemlər və yekun hesabat
```

## Əsas nəticələr

- 23 613 etibarlı qiymət, orta yekun bal 68.71, keçid faizi 90.92%
- Ən yüksək orta bal: İnformasiya texnologiyaları və kibertəhlükəsizlik (71.65); ən aşağı: Mexanika və maşınqayırma (63.65)
- Qaib faizi ilə yekun bal arasında korrelyasiya: r = −0.39
