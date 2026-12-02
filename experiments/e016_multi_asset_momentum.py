"""E016: multi-asset dual momentum (top 3 of 8 by 12-month total return, SHY filter).

Pre-registration: prereg/E016_multi_asset_momentum.md. Data: Bigdata.com monthly total returns.
Modes: default debug (train + validation, nothing recorded); APEX_RECORD=1 records validation;
APEX_HOLDOUT=1 logs holdout access and evaluates it.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import HOLDOUT_ON, ROOT, jsonable, ledger, record, stats, write_report  # noqa: E402

PREREG = "E016_multi_asset_momentum.md"
DATA = ROOT / "data/raw/multi_asset_bigdata/20261202_monthly_total_returns.csv"
RISKY = ["SPY", "EFA", "EEM", "VNQ", "GLD", "DBC", "IEF", "TLT"]
CASH = "SHY"
TOP, LOOKBACK, COST = 3, 12, 0.0010
PERIODS = {"train": ("2007-01", "2013-12"), "validation": ("2014-01", "2019-12"),
           "holdout": ("2020-01", "2026-11")}


def load() -> pd.DataFrame:
    df = pd.read_csv(DATA, index_col=0)
    df.index = pd.PeriodIndex(df.index, freq="M")
    return df


def strategy(tr: pd.DataFrame) -> pd.DataFrame:
    mom = (1 + tr).rolling(LOOKBACK).apply(np.prod, raw=True) - 1   # 12m TR ending month t
    rows, prev = [], pd.Series(0.0, index=RISKY + [CASH])
    for i in range(LOOKBACK, len(tr) - 1):
        t, nxt = tr.index[i], tr.index[i + 1]
        m = mom.loc[t]
        if m[RISKY + [CASH]].isna().any():
            continue
        w = pd.Series(0.0, index=RISKY + [CASH])
        for a in m[RISKY].sort_values(ascending=False).index[:TOP]:
            w[a if m[a] >= m[CASH] else CASH] += 1 / TOP
        turnover = (w - prev).abs().sum()
        r_next = tr.loc[nxt, RISKY + [CASH]]
        strat = float((w * r_next).sum()) - COST * turnover
        bench = {"SPY": r_next["SPY"], "sixty_forty": 0.6 * r_next["SPY"] + 0.4 * r_next["IEF"],
                 "eq8": r_next[RISKY].mean()}
        rows.append({"month": nxt, "strategy": strat, "cash": r_next[CASH], **bench,
                     "holdings": ",".join(f"{k}" for k, v in w.items() if v > 0 for _ in range(int(round(v * TOP)))),
                     "turnover": turnover})
        prev = w
    return pd.DataFrame(rows).set_index("month")


def perf(r: pd.Series, cash: pd.Series) -> dict:
    ex = r - cash
    cum = (1 + r).cumprod()
    return {"cagr": float(cum.iloc[-1] ** (12 / len(r)) - 1),
            "vol": float(r.std() * np.sqrt(12)),
            "sharpe": float(ex.mean() / ex.std() * np.sqrt(12)),
            "max_dd": float((cum / cum.cummax() - 1).min())}


def evaluate(df: pd.DataFrame, lo: str, hi: str) -> dict:
    d = df.loc[pd.Period(lo, "M"):pd.Period(hi, "M")]
    out = {"months": len(d), "start": str(d.index[0]), "end": str(d.index[-1])}
    for k in ["strategy", "SPY", "sixty_forty", "eq8"]:
        out[k] = perf(d[k], d.cash)
    bs = stats.bootstrap_sharpe_diff(d.strategy - d.cash, d.SPY - d.cash, n_boot=5000)
    out["sharpe_diff_vs_spy"] = bs
    out["avg_turnover"] = float(d.turnover.mean())
    return out


def main():
    df = strategy(load())
    names = ["train", "validation"] + (["holdout"] if HOLDOUT_ON else [])
    if HOLDOUT_ON:
        ledger.holdout_guard("E016", PREREG, reason="validation passed; owner approved full test")
    res = {k: evaluate(df, *PERIODS[k]) for k in names}
    v = res["validation"]["sharpe_diff_vs_spy"]
    pass_val = v["sr_diff"] > 0 and v["p_diff_le_0"] < 0.05
    if HOLDOUT_ON:
        h = res["holdout"]["sharpe_diff_vs_spy"]
        ok = pass_val and h["sr_diff"] > 0 and h["p_diff_le_0"] < 0.05
        verdict = "SUPPORTED (holdout)" if ok else "NOT SUPPORTED (holdout)"
    else:
        verdict = "PASSED VALIDATION (holdout pending)" if pass_val else "NOT SUPPORTED (validation)"
    print(json.dumps(jsonable({"results": res, "verdict": verdict}), indent=1))

    L = ["# E016: multi-asset dual momentum\n", f"Verdict: **{verdict}**\n",
         "Each month: hold the top 3 of SPY, EFA, EEM, VNQ, GLD, DBC, IEF, TLT by 12-month total "
         "return; any of the 3 trailing short-term Treasuries (SHY) is replaced by SHY. 10 bps costs.\n"]
    for k, r in res.items():
        L.append(f"## {k} ({r['start']} to {r['end']}, {r['months']} months)\n")
        L.append("| portfolio | CAGR | volatility | Sharpe | max drawdown |\n|---|---|---|---|---|")
        for p in ["strategy", "SPY", "sixty_forty", "eq8"]:
            x = r[p]
            L.append(f"| {p} | {x['cagr']:.3f} | {x['vol']:.3f} | {x['sharpe']:.2f} | {x['max_dd']:.3f} |")
        b = r["sharpe_diff_vs_spy"]
        L.append(f"\nSharpe difference vs SPY: {b['sr_diff']:.2f} (95% CI {b['ci95'][0]:.2f} to "
                 f"{b['ci95'][1]:.2f}; one-sided p {b['p_diff_le_0']:.3f}). Avg monthly turnover "
                 f"{r['avg_turnover']:.2f}.\n")
    write_report("E016_multi_asset_momentum", "\n".join(L) + "\n")
    record("E016", "Multi-asset dual momentum, monthly", PREREG, "experiments/e016_multi_asset_momentum.py",
           {"top": TOP, "lookback": LOOKBACK, "cost": COST, "universe": RISKY, "cash": CASH},
           jsonable(res), verdict)
    last = df.iloc[-1]
    print("latest holding month", df.index[-1], last.holdings)


if __name__ == "__main__":
    main()
