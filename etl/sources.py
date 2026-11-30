"""Download and cache OpenDOSM and BNM datasets."""
from __future__ import annotations

import time
from pathlib import Path

import pandas as pd
import requests

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "data" / "raw"
RAW.mkdir(parents=True, exist_ok=True)

UA = {"User-Agent": "KerjaMismatch/0.1 (open-data research)"}
API = "https://api.data.gov.my/opendosm?id={name}&limit=100000"
BNM = "https://data.bnm.gov.my/dataset/{name}.csv"


def _get(url: str, timeout: int = 120) -> requests.Response:
    last = None
    for attempt in range(3):
        try:
            response = requests.get(url, headers=UA, timeout=timeout)
            response.raise_for_status()
            return response
        except Exception as exc:  # noqa: BLE001
            last = exc
            time.sleep(2 * (attempt + 1))
    raise RuntimeError(f"Failed to fetch {url}: {last}")


def api(name: str, *, refresh: bool = False) -> pd.DataFrame:
    path = RAW / f"{name}.csv"
    if refresh or not path.exists():
        frame = pd.DataFrame(_get(API.format(name=name)).json())
        frame.to_csv(path, index=False)
    return pd.read_csv(path)


def bnm(name: str, *, refresh: bool = False) -> pd.DataFrame:
    path = RAW / f"bnm_{name}.csv"
    if refresh or not path.exists():
        path.write_bytes(_get(BNM.format(name=name)).content)
    return pd.read_csv(path)
