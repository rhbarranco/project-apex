"""E005: volatility-managed equity exposure (monthly-data analogue of Moreira & Muir 2017)."""
import sys

import pandas as pd

from common import (HOLDOUT_ON, backtest, jsonable, ledger, panel, periods, record, stats,
                    write_report, fmt_perf_table)

PREREG, CODE = "E005_vol_managed.md", "experiments/e005_vol_managed.py"
VARIANTS = {"E005a_cap1.0": 1.0, "E005b_cap1.5": 1.5}


def weights(P: pd.DataFrame, cap: float) -> pd.Series:
    sigma = P["ret_total"].rolling(6).std()
    target = sigma.expanding().median()
    return (target / sigma).clip(upper=cap)


def sma10(P):
    m = P["price"].rolling(10).mean()
    return (P["price"] > m).astype(float).where(m.notna())


def evaluate(vid, cap, P):
    w = weights(P, cap)
    start_mask = w.notna() & sma10(P).notna()
    w = w.where(start_mask)
    bh = backtest.run(pd.Series(1.0, index=P.index).where(start_mask), P["ret_total"], P["cash_zero"])
    s0 = backtest.run(w, P["ret_total"], P["cash_zero"], max_weight=cap, borrow_ret=P["cash_longrate"])
    s1 = backtest.run(w, P["ret_total"], P["cash_longrate"], max_weight=cap)
    tr = backtest.run(sma10(P).where(start_mask), P["ret_total"], P["cash_zero"])
    per = periods(HOLDOUT_ON)
    if HOLDOUT_ON:
        ledger.holdout_guard(vid, PREREG)
    out = {}
    for name, (a, b) in per.items():
        sl = lambda df: backtest.slice_period(df, a, b)
        out[name] = {
            "buy_hold": stats.perf(sl(bh)["net"]),
            "volmanaged_cash0": stats.perf(sl(s0)["net"]),
            "volmanaged_cash_longrate": stats.perf(sl(s1)["net"]),
            "sma10_reference": stats.perf(sl(tr)["net"]),
            "avg_weight": float(sl(s0)["w"].mean()),
            "annual_turnover": float(sl(s0)["turnover"].sum() / (len(sl(s0)) / 12)),
            "sr_diff_vs_bh": stats.bootstrap_sharpe_diff(sl(s0)["net"], sl(bh)["net"]),
            "sr_diff_vs_sma10": stats.bootstrap_sharpe_diff(sl(s0)["net"], sl(tr)["net"]),
        }
    return out


def verdict(res):
    if res["validation"]["sr_diff_vs_bh"]["ci95"][0] <= 0:
        return "NOT SUPPORTED (failed at validation stage; holdout not used)"
    if "holdout" not in res:
        return "PASSED VALIDATION (holdout pending)"
    ok = all(res[k]["sr_diff_vs_bh"]["ci95"][0] > 0 for k in ("validation", "holdout"))
    if ok:
        return "SUPPORTED"
    dd = abs(res["holdout"]["volmanaged_cash0"]["max_drawdown"]) < abs(res["holdout"]["buy_hold"]["max_drawdown"])
    return "MIXED (drawdown reduced; Sharpe gain not significant)" if dd else "NOT SUPPORTED"


if __name__ == "__main__":
    P = panel()
    for vid in (sys.argv[1:] or VARIANTS):
        res = evaluate(vid, VARIANTS[vid], P)
        v = verdict(res)
        record(vid, f"Volatility-managed exposure, cap {VARIANTS[vid]}", PREREG, CODE,
               {"vol_window": 6, "target": "expanding median", "cap": VARIANTS[vid], "skip": 1},
               jsonable(res), v)
        txt = f"# {vid} — volatility-managed exposure\n\n**Verdict:** {v}\n\n"
        for per, r in res.items():
            d, e = r["sr_diff_vs_bh"], r["sr_diff_vs_sma10"]
            txt += f"## {per}\n" + fmt_perf_table({k: r[k] for k in ("buy_hold", "volmanaged_cash0", "volmanaged_cash_longrate", "sma10_reference")})
            txt += (f"\nAverage weight {r['avg_weight']:.2f}; turnover {r['annual_turnover']:.2f}x/yr. "
                    f"Sharpe diff vs buy-hold {d['sr_diff']:+.3f} [{d['ci95'][0]:+.3f}, {d['ci95'][1]:+.3f}]; "
                    f"vs SMA10 {e['sr_diff']:+.3f} [{e['ci95'][0]:+.3f}, {e['ci95'][1]:+.3f}].\n\n")
        print(write_report(vid, txt)); print(txt)
