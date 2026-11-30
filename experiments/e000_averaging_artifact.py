"""E000: does month-averaging create spurious trend-following profits?"""
import numpy as np
import pandas as pd

from common import (HOLDOUT_ON, backtest, panel, record, stats, write_report, SPLITS)

ID, PREREG, CODE = "E000", "E000_averaging_artifact.md", "experiments/e000_averaging_artifact.py"


def sma_weights(price: pd.Series, n: int = 10) -> pd.Series:
    return (price > price.rolling(n).mean()).astype(float).where(price.rolling(n).mean().notna())


def synthetic(n_paths=500, months=1200, days=21, sd=0.01, seed=11):
    rng = np.random.default_rng(seed)
    out = {0: [], 1: []}
    idx = pd.date_range("1900-01-01", periods=months, freq="MS")
    for _ in range(n_paths):
        logp = np.cumsum(rng.normal(0, sd, months * days))
        avg = pd.Series(np.exp(logp).reshape(months, days).mean(axis=1), index=idx)
        r = avg.pct_change()
        w = sma_weights(avg)
        for skip in (0, 1):
            bt = backtest.run(w, r, pd.Series(0.0, index=idx), skip=skip, cost_multiplier=0)
            timing = bt["gross"] - 0.5 * bt["r_asset"]  # pre-registered: strategy minus 0.5 x asset
            out[skip].append(timing.mean() / timing.std() * np.sqrt(12))
    return {f"skip{s}": {"mean_sharpe": float(np.mean(v)), "p05": float(np.quantile(v, .05)),
                         "p95": float(np.quantile(v, .95))} for s, v in out.items()}


def real_train():
    p = panel()
    w = sma_weights(p["price"])
    res = {}
    for skip in (0, 1):
        bt = backtest.run(w, p["ret_total"], p["cash_zero"], skip=skip)
        bt = backtest.slice_period(bt, *SPLITS["train"])
        res[f"skip{skip}"] = stats.perf(bt["net"])
    return res


if __name__ == "__main__":
    syn = synthetic()
    real = real_train()
    adopt = syn["skip0"]["mean_sharpe"] > 0.1 and abs(syn["skip1"]["mean_sharpe"]) < 0.05
    verdict = ("SUPPORTED: averaging artifact confirmed; adopt skip=1 for averaged-price data"
               if adopt else "NOT SUPPORTED: no material artifact under the pre-registered thresholds")
    results = {"synthetic_random_walk": syn, "real_train_sma10": real}
    record(ID, "Monthly-average price artifact", PREREG, CODE,
           {"n_paths": 500, "months": 1200, "rule": "SMA10"}, results, verdict)
    txt = f"""# E000 — Monthly-average artifact

**Verdict:** {verdict}

## Synthetic random walk (no true predictability), SMA10, no costs
| execution | mean annualized Sharpe | 5th pct | 95th pct |
|---|---|---|---|
| skip=0 (naive) | {syn['skip0']['mean_sharpe']:.3f} | {syn['skip0']['p05']:.3f} | {syn['skip0']['p95']:.3f} |
| skip=1 (clean) | {syn['skip1']['mean_sharpe']:.3f} | {syn['skip1']['p05']:.3f} | {syn['skip1']['p95']:.3f} |

## Real S&P composite, train period 1871-1949, SMA10, net of costs, cash = 0
| execution | CAGR | Sharpe | MaxDD |
|---|---|---|---|
| skip=0 | {real['skip0']['cagr']:.3%} | {real['skip0']['sharpe_ann']:.3f} | {real['skip0']['max_drawdown']:.1%} |
| skip=1 | {real['skip1']['cagr']:.3%} | {real['skip1']['sharpe_ann']:.3f} | {real['skip1']['max_drawdown']:.1%} |

Interpretation: any trend-following result computed on monthly-average prices without a skip month
is contaminated. Many popular long-history backtests use exactly this data naively.
"""
    print(write_report("E000_averaging_artifact", txt))
    print(txt)
