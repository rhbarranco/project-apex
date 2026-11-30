"""Shiller dataset: cleaning and point-in-time (PIT) feature construction.

Conventions
-----------
* Index = month start date t. Price P_t is the AVERAGE of daily closes in month t,
  so it is known only at the END of month t.
* A feature labelled for month t uses only information published by the end of month t.
* Zeros in the mirror mean "not available"; they are converted to NaN, never treated as data.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from ..config import (CPI_LAG_POST1913, CPI_LAG_PRE1913, EARNINGS_LAG_POST1926,
                      EARNINGS_LAG_PRE1926)
from .acquire import latest

FUNDAMENTAL_COLS = ["Dividend", "Earnings", "Consumer Price Index", "Long Interest Rate",
                    "Real Price", "Real Dividend", "Real Earnings", "PE10"]


def load_raw(path=None) -> pd.DataFrame:
    path = path or latest("shiller_sp500_monthly")
    df = pd.read_csv(path, parse_dates=["Date"]).set_index("Date").sort_index()
    df[FUNDAMENTAL_COLS] = df[FUNDAMENTAL_COLS].replace(0.0, np.nan)
    df = df.rename(columns={"SP500": "price", "Dividend": "div", "Earnings": "earn",
                            "Consumer Price Index": "cpi", "Long Interest Rate": "long_rate",
                            "PE10": "cape_shiller"})
    # Methodology break: after the last month with fundamentals, the mirror appends FRED
    # prices whose monthly construction is unverified. Flag those rows.
    last_fund = df["earn"].last_valid_index()
    df["price_methodology_verified"] = df.index <= last_fund
    return df


def _lagged(series: pd.Series, lag_fn) -> pd.Series:
    """Shift a series by a date-dependent number of months (positional, no look-ahead)."""
    vals = series.to_numpy()
    out = np.full(len(series), np.nan)
    for i, t in enumerate(series.index):
        j = i - lag_fn(t)
        if j >= 0:
            out[i] = vals[j]
    return pd.Series(out, index=series.index, name=series.name)


def earnings_lag(t: pd.Timestamp) -> int:
    return EARNINGS_LAG_PRE1926 if t.year < 1927 else EARNINGS_LAG_POST1926


def cpi_lag(t: pd.Timestamp) -> int:
    return CPI_LAG_PRE1913 if t.year < 1914 else CPI_LAG_POST1913


def build_panel(raw: pd.DataFrame | None = None) -> pd.DataFrame:
    """Returns (realized returns) + (PIT features). Returns are outcomes, features are inputs."""
    d = load_raw() if raw is None else raw
    out = pd.DataFrame(index=d.index)
    out["price"] = d["price"]
    out["price_methodology_verified"] = d["price_methodology_verified"]

    # ---- Realized outcomes (used only as targets / P&L) ----
    out["ret_price"] = d["price"].pct_change(fill_method=None)
    out["ret_total"] = (d["price"] + d["div"] / 12.0) / d["price"].shift(1) - 1.0
    infl = d["cpi"] / d["cpi"].shift(1) - 1.0
    out["infl"] = infl
    out["ret_total_real"] = (1 + out["ret_total"]) / (1 + infl) - 1.0
    # Cash proxies (bounds; no T-bill series before 1953 in this dataset):
    #   lower bound 0, upper bound = prior month's long-term yield / 12 (includes a term premium)
    out["cash_zero"] = 0.0
    out["cash_longrate"] = d["long_rate"].shift(1) / 100.0 / 12.0

    # ---- PIT features (information known at end of month t) ----
    p = d["price"]
    out["f_mom1"] = p / p.shift(1) - 1
    out["f_mom3"] = p / p.shift(3) - 1
    out["f_mom6"] = p / p.shift(6) - 1
    out["f_mom12"] = p / p.shift(12) - 1
    out["f_sma10_gap"] = p / p.rolling(10).mean() - 1
    out["f_vol12"] = out["ret_price"].rolling(12).std()
    out["f_long_rate"] = d["long_rate"]  # monthly average yield, known at month end
    out["f_long_rate_chg12"] = d["long_rate"] - d["long_rate"].shift(12)

    cpi_pit = _lagged(d["cpi"], cpi_lag)
    earn_pit = _lagged(d["earn"], earnings_lag)
    # Real earnings deflated by the CPI that would have been known when the earnings were known.
    real_earn_pit = earn_pit / _lagged(d["cpi"], lambda t: earnings_lag(t) + cpi_lag(t))
    real_price_pit = p / cpi_pit
    avg10 = real_earn_pit.rolling(120, min_periods=120).mean()
    out["f_cape_pit"] = real_price_pit / avg10
    out["f_log_cape_pit"] = np.log(out["f_cape_pit"])
    out["f_earn_yield_pit"] = earn_pit / p
    div_pit = _lagged(d["div"], earnings_lag)  # same interpolation issue as earnings
    out["f_div_yield_pit"] = div_pit / p
    out["f_infl12_pit"] = cpi_pit / cpi_pit.shift(12) - 1
    return out


def forward_real_return(panel: pd.DataFrame, months: int, skip: int = 1) -> pd.Series:
    """Annualized real total return over `months`, starting `skip` months after t.
    Target only; it uses future data by definition."""
    r = np.log1p(panel["ret_total_real"])
    fwd = r[::-1].rolling(months, min_periods=months).sum()[::-1]   # sum of r_t..r_{t+months-1}
    fwd = fwd.shift(-(1 + skip))                                     # starts at t+1+skip
    return np.expm1(fwd * 12.0 / months)
