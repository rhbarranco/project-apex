"""Statistical validation toolkit.

PSR / DSR follow Bailey & Lopez de Prado (2012, 2014). SR inputs are per-period (monthly),
non-annualized; kurtosis is raw (normal = 3).
"""
from __future__ import annotations

import numpy as np
import pandas as pd
from scipy import stats as st

EULER_GAMMA = 0.5772156649015329


def perf(ret: pd.Series, rf: pd.Series | None = None, periods: int = 12) -> dict:
    ret = ret.dropna()
    ex = ret - (rf.reindex(ret.index).fillna(0) if rf is not None else 0.0)
    wealth = (1 + ret).cumprod()
    dd = wealth / wealth.cummax() - 1
    years = len(ret) / periods
    downside = ex[ex < 0]
    sr_m = ex.mean() / ex.std(ddof=1) if ex.std(ddof=1) > 0 else np.nan
    return {
        "months": int(len(ret)),
        "start": str(ret.index[0].date()) if len(ret) else None,
        "end": str(ret.index[-1].date()) if len(ret) else None,
        "cagr": float(wealth.iloc[-1] ** (1 / years) - 1) if years > 0 else np.nan,
        "vol_ann": float(ret.std(ddof=1) * np.sqrt(periods)),
        "sharpe_ann": float(sr_m * np.sqrt(periods)),
        "sharpe_monthly": float(sr_m),
        "sortino_ann": float(ex.mean() / np.sqrt((downside ** 2).mean()) * np.sqrt(periods))
        if len(downside) else np.nan,
        "max_drawdown": float(dd.min()),
        "skew": float(st.skew(ex)),
        "kurtosis_raw": float(st.kurtosis(ex, fisher=False)),
    }


def psr(sr: float, n: int, skew: float, kurt: float, sr_star: float = 0.0) -> float:
    denom = np.sqrt(max(1e-12, 1 - skew * sr + (kurt - 1) / 4 * sr ** 2))
    return float(st.norm.cdf((sr - sr_star) * np.sqrt(n - 1) / denom))


def expected_max_sr(n_trials: int, var_sr: float) -> float:
    """Expected maximum of n_trials SR estimates under the null of zero true SR."""
    if n_trials <= 1:
        return 0.0
    z1 = st.norm.ppf(1 - 1 / n_trials)
    z2 = st.norm.ppf(1 - 1 / (n_trials * np.e))
    return float(np.sqrt(var_sr) * ((1 - EULER_GAMMA) * z1 + EULER_GAMMA * z2))


def dsr(sr: float, n: int, skew: float, kurt: float, n_trials: int, var_sr: float) -> float:
    return psr(sr, n, skew, kurt, sr_star=expected_max_sr(n_trials, var_sr))


def newey_west_tstat(x: pd.Series, lags: int | None = None) -> float:
    x = np.asarray(pd.Series(x).dropna(), dtype=float)
    n = len(x)
    lags = lags if lags is not None else int(np.floor(4 * (n / 100) ** (2 / 9)))
    e = x - x.mean()
    s = e @ e / n
    for L in range(1, lags + 1):
        s += 2 * (1 - L / (lags + 1)) * (e[L:] @ e[:-L]) / n
    return float(x.mean() / np.sqrt(s / n))


def stationary_bootstrap_idx(n: int, mean_block: float, rng: np.random.Generator) -> np.ndarray:
    idx = np.empty(n, dtype=int)
    idx[0] = rng.integers(n)
    p = 1.0 / mean_block
    for i in range(1, n):
        idx[i] = rng.integers(n) if rng.random() < p else (idx[i - 1] + 1) % n
    return idx


def bootstrap_sharpe_diff(a: pd.Series, b: pd.Series, n_boot: int = 2000,
                          mean_block: float = 12.0, seed: int = 7) -> dict:
    """Paired stationary bootstrap of annualized SR(a) - SR(b). Preserves autocorrelation
    and the cross-correlation between the two strategies."""
    df = pd.concat([a, b], axis=1).dropna().to_numpy()
    rng = np.random.default_rng(seed)

    def sr(x):
        return x.mean(axis=0) / x.std(axis=0, ddof=1) * np.sqrt(12)

    point = sr(df)
    diffs = np.empty(n_boot)
    for k in range(n_boot):
        s = sr(df[stationary_bootstrap_idx(len(df), mean_block, rng)])
        diffs[k] = s[0] - s[1]
    return {
        "sr_diff": float(point[0] - point[1]),
        "ci95": [float(np.quantile(diffs, 0.025)), float(np.quantile(diffs, 0.975))],
        "p_diff_le_0": float((diffs <= 0).mean()),
    }


def oos_r2(actual: pd.Series, model: pd.Series, bench: pd.Series) -> float:
    d = pd.concat([actual, model, bench], axis=1).dropna()
    a, m, b = d.iloc[:, 0], d.iloc[:, 1], d.iloc[:, 2]
    return float(1 - ((a - m) ** 2).sum() / ((a - b) ** 2).sum())


def clark_west(actual: pd.Series, model: pd.Series, bench: pd.Series, nw_lags: int) -> dict:
    """Clark-West (2007) MSPE-adjusted test for nested models; HAC t-stat with nw_lags."""
    d = pd.concat([actual, model, bench], axis=1).dropna()
    a, m, b = d.iloc[:, 0], d.iloc[:, 1], d.iloc[:, 2]
    f = (a - b) ** 2 - ((a - m) ** 2 - (b - m) ** 2)
    t = newey_west_tstat(f, lags=nw_lags)
    return {"cw_tstat": t, "p_one_sided": float(1 - st.norm.cdf(t)), "n": int(len(d))}


def brier(p: pd.Series, y: pd.Series) -> float:
    d = pd.concat([p, y], axis=1).dropna()
    return float(((d.iloc[:, 0] - d.iloc[:, 1]) ** 2).mean())
