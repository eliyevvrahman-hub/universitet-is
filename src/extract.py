"""EXTRACT: müxtəlif formatlı faylların oxunması."""
import hashlib
import json
from pathlib import Path

import pandas as pd


def read_source(path: Path) -> pd.DataFrame:
    """Faylın genişlənməsinə görə uyğun oxuyucunu seçir. Bütün sütunlar mətn kimi oxunur."""
    if path.suffix == ".csv":
        return pd.read_csv(path, dtype=str, encoding="utf-8")
    if path.suffix == ".json":
        data = json.loads(path.read_text(encoding="utf-8"))
        return pd.json_normalize(data["muellimler"])
    if path.suffix == ".xlsx":
        return pd.read_excel(path)
    raise ValueError(f"Dəstəklənməyən format: {path.name}")


def file_hash(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()
