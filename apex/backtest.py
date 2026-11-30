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
        skip: int = DEFAULT_EXECUTION_SKIP, cost_multiplier: float = 1.0,
        max_weight: float = 1.0, borrow_spread_annual: float = 0.01,
        borrow_ret: pd.Series | None = None) -> pd.DataFrame:
    """max_weight > 1 allows leverage; the borrowed portion pays borrow_ret (default: cash_ret)
    plus borrow_spread_annual."""
    w = weights.clip(0.0, max_weight)
    held = w.shift(1 + skip)
    b = (borrow_ret if borrow_ret is not None else cash_ret)
    df = pd.DataFrame({"w": held, "r_asset": asset_ret, "r_cash": cash_ret, "r_borrow": b}).dropna()
    turnover = df["w"].diff().abs().fillna(df["w"].abs())  # initial purchase counts
    cost = turnover * cost_bps_series(df.index) * cost_multiplier / 1e4
    cash_w = 1 - df["w"]
    financing = np.where(cash_w >= 0, cash_w * df["r_cash"],
                         cash_w * (df["r_borrow"] + borrow_spread_annual / 12))
    df["gross"] = df["w"] * df["r_asset"] + financing
    df = df.drop(columns="r_borrow")
    df["cost"] = cost
    df["net"] = df["gross"] - cost
    df["turnover"] = turnover
    return df


def slice_period(df: pd.DataFrame, start: str, end: str) -> pd.DataFrame:
    return df.loc[pd.Timestamp(start):pd.Timestamp(end)]
