"""Single-asset (index vs cash) monthly backtester.

Timing contract
---------------
weights[t]  : target equity weight decided at END of month t from PIT info only.
skip        : months between decision and the first return it earns.
              Held during month k = t + 1 + skip.
Costs       : one-way bps x |change in weight|, charged in the month the trade occurs,
              using the era schedule in config (no cheaper override without logging).
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from .config import COST_SCHEDULE_BPS, DEFAULT_EXECUTION_SKIP


def cost_bps_series(index: pd.DatetimeIndex) -> pd.Series:
    s = pd.Series(np.nan, index=index)
    for start, bps in COST_SCHEDULE_BPS:
        s[index >= pd.Timestamp(start)] = bps
    return s


def run(weights: pd.Series, asset_ret: pd.Series, cash_ret: pd.Series,
        skip: int = DEFAULT_EXECUTION_SKIP, cost_multiplier: float = 1.0) -> pd.DataFrame:
    w = weights.clip(0.0, 1.0)
    held = w.shift(1 + skip)
    df = pd.DataFrame({"w": held, "r_asset": asset_ret, "r_cash": cash_ret}).dropna()
    turnover = df["w"].diff().abs().fillna(df["w"].abs())  # initial purchase counts
    cost = turnover * cost_bps_series(df.index) * cost_multiplier / 1e4
    df["gross"] = df["w"] * df["r_asset"] + (1 - df["w"]) * df["r_cash"]
    df["cost"] = cost
    df["net"] = df["gross"] - cost
    df["turnover"] = turnover
    return df


def slice_period(df: pd.DataFrame, start: str, end: str) -> pd.DataFrame:
    return df.loc[pd.Timestamp(start):pd.Timestamp(end)]
