"""Candidate pattern library for the discovery engine (E006) and state vectors (E007).

Every non-calendar signal for month t uses only information available at the end of month t.
Calendar signals describe the TARGET month (t+2 under skip=1); the calendar is known in advance.
"""
from __future__ import annotations

import numpy as np
import pandas as pd


def _expanding_z(s: pd.Series) -> pd.Series:
    return (s - s.expanding(60).mean()) / s.expanding(60).std()


def market_signals(P: pd.DataFrame) -> pd.DataFrame:
    p, r = P["price"], P["ret_total"]
    S = {}
    for n in (1, 2, 3, 6, 9, 12, 18, 24, 36, 60):
        S[f"mom{n}"] = p / p.shift(n) - 1
    for n in (3, 6, 10, 12, 24):
        S[f"sma{n}_gap"] = p / p.rolling(n).mean() - 1
    vol = {}
    for n in (3, 6, 12, 24):
        vol[n] = r.rolling(n).std()
        S[f"vol{n}"] = vol[n]
    S["vol6_over_vol24"] = vol[6] / vol[24]
    for n in (12, 24, 60):
        S[f"drawdown{n}"] = p / p.rolling(n).max() - 1
    m1 = p / p.shift(1) - 1
    S["crash_month_lt_-5pct"] = (m1 < -0.05).astype(float).where(m1.notna())
    S["surge_month_gt_+5pct"] = (m1 > 0.05).astype(float).where(m1.notna())
    up = (m1 > 0).astype(int)
    streak, cur = [], 0
    for u, valid in zip(up, m1.notna()):
        if not valid:
            streak.append(np.nan); cur = 0; continue
        cur = (cur + 1 if cur >= 0 else 1) if u else (cur - 1 if cur <= 0 else -1)
        streak.append(cur)
    S["streak"] = pd.Series(streak, index=P.index)
    lr = P["f_long_rate"]
    S["long_rate"] = lr
    S["long_rate_chg3"] = lr - lr.shift(3)
    S["long_rate_chg12"] = lr - lr.shift(12)
    S["real_long_rate"] = lr / 100 - P["f_infl12_pit"]
    S["infl12"] = P["f_infl12_pit"]
    S["infl12_chg12"] = P["f_infl12_pit"] - P["f_infl12_pit"].shift(12)
    S["log_cape"] = P["f_log_cape_pit"]
    S["cape_z"] = _expanding_z(P["f_log_cape_pit"])
    S["earn_yield"] = P["f_earn_yield_pit"]
    S["earn_yield_minus_long_rate"] = P["f_earn_yield_pit"] - lr / 100
    S["div_yield"] = P["f_div_yield_pit"]
    high_vol = (vol[12] > vol[12].expanding(60).median()).astype(float).where(vol[12].notna())
    high_cape = (S["cape_z"] > 0).astype(float).where(S["cape_z"].notna())
    S["mom12_x_highvol"] = S["mom12"] * high_vol
    S["sma10gap_x_highcape"] = S["sma10_gap"] * high_cape
    return pd.DataFrame(S, index=P.index)


def calendar_signals(index: pd.DatetimeIndex, skip: int = 1) -> pd.DataFrame:
    target = index + pd.DateOffset(months=1 + skip)
    C = {}
    for m in range(1, 13):
        C[f"cal_month_{m:02d}"] = (target.month == m).astype(float)
    names = {0: "election", 1: "post_election", 2: "midterm", 3: "pre_election"}
    for k, nm in names.items():
        C[f"cal_cycle_{nm}"] = (target.year % 4 == k).astype(float)
    C["cal_nov_apr"] = np.isin(target.month, [11, 12, 1, 2, 3, 4]).astype(float)
    return pd.DataFrame(C, index=index)


def analog_state(P: pd.DataFrame) -> pd.DataFrame:
    S = market_signals(P)
    X = pd.DataFrame({
        "mom1": S["mom1"], "mom3": S["mom3"], "mom12": S["mom12"], "sma10_gap": S["sma10_gap"],
        "vol6": S["vol6"], "drawdown24": S["drawdown24"], "log_cape": S["log_cape"],
        "long_rate": S["long_rate"], "long_rate_chg12": S["long_rate_chg12"], "infl12": S["infl12"],
    })
    return (X - X.expanding(60).mean()) / X.expanding(60).std()
