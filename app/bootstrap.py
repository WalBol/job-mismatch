"""Restore the SQLite database on first run."""
from __future__ import annotations

import gzip
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DB = ROOT / "data" / "kerja_mismatch.db"
GZ = ROOT / "data" / "kerja_mismatch.db.gz"


def ensure_db() -> Path:
    if DB.exists() and DB.stat().st_size > 10_000:
        return DB
    if not GZ.exists():
        raise RuntimeError("Missing database. Run `python -m etl.build` first.")
    DB.parent.mkdir(parents=True, exist_ok=True)
    tmp = DB.with_suffix(".tmp")
    with gzip.open(GZ, "rb") as src, tmp.open("wb") as dst:
        shutil.copyfileobj(src, dst)
    tmp.replace(DB)
    return DB
