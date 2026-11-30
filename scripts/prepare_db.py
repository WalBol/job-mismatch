"""Restore the SQLite database from the compressed copy in the repo."""
from __future__ import annotations

import gzip
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DB = ROOT / "data" / "kerja_mismatch.db"
GZ = ROOT / "data" / "kerja_mismatch.db.gz"


def main() -> None:
    if DB.exists():
        print(f"database exists: {DB}")
        return
    if not GZ.exists():
        raise SystemExit("missing data/kerja_mismatch.db.gz; run python -m etl.build")
    DB.parent.mkdir(parents=True, exist_ok=True)
    with gzip.open(GZ, "rb") as src, DB.open("wb") as dst:
        shutil.copyfileobj(src, dst)
    print(f"restored {DB} ({DB.stat().st_size / 1e6:.2f} MB)")


if __name__ == "__main__":
    main()
