"""Build the Kerja Mismatch SQLite database from OpenDOSM + BNM."""
from __future__ import annotations

import gzip
import sqlite3
from pathlib import Path

import pandas as pd

from . import sources

ROOT = Path(__file__).resolve().parent.parent
DB_PATH = ROOT / "data" / "kerja_mismatch.db"
GZ_PATH = ROOT / "data" / "kerja_mismatch.db.gz"


def log(message: str) -> None:
    print(f"[build] {message}", flush=True)


def write(df: pd.DataFrame, conn: sqlite3.Connection, table: str) -> None:
    df.to_sql(table, conn, if_exists="replace", index=False)
    log(f"{table}: {len(df):,} rows")


def build_sru(conn: sqlite3.Connection) -> None:
    age = sources.api("lfs_qtr_sru_age").rename(columns={"sru": "value"})
    write(age, conn, "sru_age")

    sex = sources.api("lfs_qtr_sru_sex").rename(columns={"sru": "value"})
    write(sex, conn, "sru_sex")


def build_youth(conn: sqlite3.Connection) -> None:
    df = sources.api("lfs_month_youth")
    write(df, conn, "youth")


def build_labour(conn: sqlite3.Connection) -> None:
    monthly = sources.api("lfs_month")
    write(monthly, conn, "lfs_month")

    state = sources.api("lfs_qtr_state")
    write(state, conn, "lfs_state")


def build_wages(conn: sqlite3.Connection) -> None:
    education = sources.api("wages_education").rename(
        columns={"wages_mean": "mean", "wages_median": "median"}
    )
    write(education, conn, "wages_education")

    certificate = sources.api("wages_certificate").rename(
        columns={"wages_mean": "mean", "wages_median": "median"}
    )
    write(certificate, conn, "wages_certificate")

    occupation = sources.api("wages_occupation").rename(
        columns={"wages_mean": "mean", "wages_median": "median"}
    )
    write(occupation, conn, "wages_occupation")

    state = sources.api("wages_state").rename(
        columns={"wages_mean": "mean", "wages_median": "median"}
    )
    write(state, conn, "wages_state")


def build_percentiles(conn: sqlite3.Connection) -> None:
    df = sources.api("formal_wages_percentile")
    write(df, conn, "formal_percentiles")


def build_cpi(conn: sqlite3.Connection) -> None:
    df = sources.api("cpi_state")
    df = df[df.division == "overall"][["date", "state", "index"]]
    write(df, conn, "cpi_state")


def build_opr(conn: sqlite3.Connection) -> None:
    df = sources.bnm("opr_decisions")
    df = df.rename(columns={"opr": "rate"})[["date", "rate", "corridor_ceiling", "corridor_floor"]]
    write(df, conn, "opr")


def build_meta(conn: sqlite3.Connection) -> None:
    meta = pd.DataFrame(
        [
            ("built_at", pd.Timestamp.now().isoformat(timespec="seconds")),
            ("sru_latest", conn.execute("SELECT MAX(date) FROM sru_age").fetchone()[0]),
            ("wages_latest", conn.execute("SELECT MAX(date) FROM wages_education").fetchone()[0]),
            ("percentile_latest", conn.execute("SELECT MAX(date) FROM formal_percentiles").fetchone()[0]),
            ("cpi_latest", conn.execute("SELECT MAX(date) FROM cpi_state").fetchone()[0]),
        ],
        columns=["key", "value"],
    )
    write(meta, conn, "meta")


def main() -> None:
    if DB_PATH.exists():
        DB_PATH.unlink()
    conn = sqlite3.connect(DB_PATH)
    try:
        build_sru(conn)
        build_youth(conn)
        build_labour(conn)
        build_wages(conn)
        build_percentiles(conn)
        build_cpi(conn)
        build_opr(conn)
        build_meta(conn)
        conn.commit()
    finally:
        conn.close()

    with DB_PATH.open("rb") as src, gzip.open(GZ_PATH, "wb", compresslevel=9) as dst:
        dst.write(src.read())
    log(f"database: {DB_PATH} ({DB_PATH.stat().st_size / 1e6:.1f} MB)")
    log(f"compressed: {GZ_PATH} ({GZ_PATH.stat().st_size / 1e6:.1f} MB)")


if __name__ == "__main__":
    main()
