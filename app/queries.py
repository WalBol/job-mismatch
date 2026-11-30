"""Read-only queries for the Kerja Mismatch app."""
from __future__ import annotations

import pandas as pd

from .db import frame, query


def summary() -> dict:
    sru = query(
        "SELECT date, value FROM sru_age WHERE age='overall' AND variable='rate' "
        "ORDER BY date DESC LIMIT 1"
    )
    persons = query(
        "SELECT date, value FROM sru_age WHERE age='overall' AND variable='persons' "
        "ORDER BY date DESC LIMIT 1"
    )
    youth = query(
        "SELECT date, value FROM sru_age WHERE age='15-24' AND variable='rate' "
        "ORDER BY date DESC LIMIT 1"
    )
    unemployment = query("SELECT * FROM youth ORDER BY date DESC LIMIT 1")
    wage = query(
        "SELECT date, median FROM wages_education WHERE sex='both' AND education='overall' "
        "ORDER BY date DESC LIMIT 1"
    )
    tertiary = query(
        "SELECT date, median FROM wages_education WHERE sex='both' AND education='tertiary' "
        "ORDER BY date DESC LIMIT 1"
    )
    secondary = query(
        "SELECT date, median FROM wages_education WHERE sex='both' AND education='secondary' "
        "ORDER BY date DESC LIMIT 1"
    )
    opr = query("SELECT * FROM opr ORDER BY date DESC LIMIT 1")
    meta = {row["key"]: row["value"] for row in query("SELECT * FROM meta")}
    return {
        "sru": dict(sru[0]) if sru else None,
        "persons": dict(persons[0]) if persons else None,
        "youth_sru": dict(youth[0]) if youth else None,
        "youth": dict(unemployment[0]) if unemployment else None,
        "wage": dict(wage[0]) if wage else None,
        "tertiary": dict(tertiary[0]) if tertiary else None,
        "secondary": dict(secondary[0]) if secondary else None,
        "opr": dict(opr[0]) if opr else None,
        "meta": meta,
    }


def sru_age() -> pd.DataFrame:
    df = frame("SELECT date, age, variable, value FROM sru_age ORDER BY date")
    rates = df[df.variable == "rate"].pivot(index="date", columns="age", values="value")
    persons = df[df.variable == "persons"].pivot(index="date", columns="age", values="value")
    rates = rates.reset_index()
    persons = persons.reset_index()
    return rates, persons


def sru_sex() -> pd.DataFrame:
    df = frame("SELECT date, sex, variable, value FROM sru_sex ORDER BY date")
    return df[df.variable == "rate"].pivot(index="date", columns="sex", values="value").reset_index()


def youth() -> pd.DataFrame:
    return frame("SELECT * FROM youth ORDER BY date")


def wages_education() -> pd.DataFrame:
    return frame(
        "SELECT date, sex, education, recipients, mean, median FROM wages_education "
        "WHERE sex='both' ORDER BY date"
    )


def wages_certificate() -> pd.DataFrame:
    return frame(
        "SELECT date, sex, certificate, recipients, mean, median FROM wages_certificate "
        "WHERE sex='both' ORDER BY date"
    )


def wages_occupation() -> pd.DataFrame:
    return frame(
        "SELECT date, sex, occupation, recipients, mean, median FROM wages_occupation "
        "WHERE sex='both' ORDER BY date"
    )


def wages_state() -> pd.DataFrame:
    return frame(
        "SELECT date, sex, state, recipients, mean, median FROM wages_state "
        "WHERE sex='both' ORDER BY date"
    )


def percentiles() -> pd.DataFrame:
    return frame("SELECT * FROM formal_percentiles ORDER BY date")


def cpi_state() -> pd.DataFrame:
    return frame('SELECT date, state, "index" FROM cpi_state ORDER BY date')


def lfs_state() -> pd.DataFrame:
    return frame("SELECT * FROM lfs_state ORDER BY date")


def opr_series() -> pd.DataFrame:
    return frame("SELECT date, rate FROM opr ORDER BY date")
