"""Philadelphia Fed Real-Time Data Set adapter (real output, monthly vintages) -> apex.pit facts.

Parsing is the independent package's reader (apex.discovery.data_upstream.read_routput); this module
adds the Apex fact contract fields. Availability convention (not verified release-time precision):
a monthly vintage becomes usable at 00:00 UTC on the first day of the following month.
Levels from different vintages can use different base years; compute growth within one vintage.
"""
from __future__ import annotations

import hashlib
from pathlib import Path

import pandas as pd

from apex.discovery.data_upstream import read_routput

ROOT = Path(__file__).resolve().parents[2]
RAW = ROOT / "data/raw/rtdsm/20261202_routputMvQd.xlsx"
PARSER_VERSION = "rtdsm-routput/1 (upstream ec7e4380)"


def facts(path: Path = RAW) -> pd.DataFrame:
    sha = hashlib.sha256(Path(path).read_bytes()).hexdigest()
    f = read_routput(path)
    f = f.assign(
        units="bn_real_usd_saar_vintage_base",
        availability_basis="conservative_convention",
        source_record_id=f.vintage_id + ":" + f.observation_period,
        source_sha256=sha,
        parser_version=PARSER_VERSION,
    )
    return f


def growth_in_vintage(f: pd.DataFrame, vintage_id: str, periods: int = 4) -> pd.Series:
    """Percent change over `periods` quarters computed inside ONE vintage (consistent base year)."""
    v = f[f.vintage_id == vintage_id].sort_values("observation_period").set_index("observation_period").value
    return v.pct_change(periods)
