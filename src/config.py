"""Layihənin yolları və verilənlər bazasına qoşulma parametrləri."""
import os
from pathlib import Path

from dotenv import load_dotenv
from sqlalchemy import URL, create_engine, text

ROOT = Path(__file__).resolve().parent.parent
RAW_DIR = ROOT / "data" / "raw"
UPDATES_DIR = ROOT / "data" / "updates"
SQL_DIR = ROOT / "sql"
OUT_DIR = ROOT / "outputs"

load_dotenv(ROOT / ".env")


def db_url(database: str | None = None) -> URL:
    """Parol koda yazılmır, yalnız mühit dəyişənlərindən oxunur."""
    return URL.create(
        "postgresql+psycopg2",
        username=os.getenv("DB_USER", "postgres"),
        password=os.getenv("DB_PASSWORD") or None,
        host=os.getenv("DB_HOST", "localhost"),
        port=int(os.getenv("DB_PORT", "5432")),
        database=database or os.getenv("DB_NAME", "universitet"),
    )


def get_engine():
    return create_engine(db_url())


def ensure_database() -> None:
    """Baza mövcud deyilsə, onu yaradır."""
    name = os.getenv("DB_NAME", "universitet")
    admin = create_engine(db_url("postgres"), isolation_level="AUTOCOMMIT")
    with admin.connect() as conn:
        found = conn.execute(
            text("SELECT 1 FROM pg_database WHERE datname = :n"), {"n": name}
        ).scalar()
        if not found:
            quoted = admin.dialect.identifier_preparer.quote(name)
            conn.execute(text(f"CREATE DATABASE {quoted} ENCODING 'UTF8' TEMPLATE template0"))
    admin.dispose()
