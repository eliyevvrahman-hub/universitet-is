"""Bütün layihəni ardıcıl işə salır: baza -> ETL -> analiz -> qrafiklər.

    python run_all.py              mövcud dataset ilə
    python run_all.py --generate   dataseti əvvəlcə yenidən yaradır
"""
import sys

from src import analysis, charts, etl, generate_data
from src.config import ensure_database, get_engine

if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    if "--generate" in sys.argv:
        generate_data.main()
    ensure_database()
    etl.run_once(get_engine())
    df, gpa, _, _ = analysis.main()
    charts.make_all(df, gpa)
