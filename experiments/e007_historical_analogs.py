"""E007: historical analog engine. Nearest-neighbor states, forecast = what followed them."""
import sys

import numpy as np
import pandas as pd

from common import (HOLDOUT_ON, backtest, jsonable, ledger, panel, record, stats, write_report,
                    SPLITS)
from apex import patterns

PREREG, CODE = "E007_historical_analogs.md", "experiments/e007_historical_analogs.py"
K = 20
HORIZONS = {"E007a_h1": 1, "E007b_h12": 12}


def outcome(P, h):
    r = np.log1p(P["ret_total"])
    if h == 1:
        return P["ret_total"].shift(-2)
    return np.expm1(r[::-1].rolling(12, min_periods=12).sum()[::-1].shift(-2))


def forecasts(P, h, start="1950-01-01"):
    X = patterns.analog_state(P)
    y = outcome(P, h)
    idx = P.index
    gap = 2 if h == 1 else 13
    rows = []
    Xv, yv = X.to_numpy(), y.to_numpy()
    for i in range(idx.get_loc(pd.Timestamp(start)), len(idx)):
        if np.isnan(Xv[i]).any():
            continue
        hist = np.arange(0, i - gap + 1)
        ok = hist[~np.isnan(Xv[hist]).any(axis=1) & ~np.isnan(yv[hist])]
        if len(ok) < 240:
            continue
        # Standardization in X used data up to each row's own date, which is PIT for both
        # the query month and the analog months.
        dist = np.sqrt(((Xv[ok] - Xv[i]) ** 2).sum(axis=1))
        nn = ok[np.argsort(dist)[:K]]
        rows.append({"date": idx[i], "analog": yv[nn].mean(), "bench": yv[ok].mean(),
                     "actual": yv[i], "nearest_dates": [str(idx[j].date()) for j in nn[:5]]})
    return pd.DataFrame(rows).set_index("date")


def score(f, P, h, a, b):
    s = f.loc[a:b].dropna(subset=["actual"])
    out = {"n": int(len(s)), "oos_r2": stats.oos_r2(s.actual, s.analog, s.bench),
           "clark_west": stats.clark_west(s.actual, s.analog, s.bench, nw_lags=3 if h == 1 else 18),
           "sign_hit_rate": float((np.sign(s.analog) == np.sign(s.actual)).mean())}
    if h == 1:
        w = (f["analog"] > 0).astype(float).reindex(P.index)
        st_ = backtest.slice_period(backtest.run(w, P["ret_total"], P["cash_zero"]), a, b)
        bh = backtest.slice_period(backtest.run(pd.Series(1.0, index=P.index).where(w.notna()),
                                                P["ret_total"], P["cash_zero"]), a, b)
        out.update({"strategy": stats.perf(st_["net"]), "buy_hold": stats.perf(bh["net"]),
                    "time_in_market": float(st_["w"].mean()),
                    "sr_diff_vs_bh": stats.bootstrap_sharpe_diff(st_["net"], bh["net"])})
    return out


if __name__ == "__main__":
    P = panel()
    for eid in (sys.argv[1:] or HORIZONS):
        h = HORIZONS[eid]
        f = forecasts(P, h)
        res = {"validation": score(f, P, h, *SPLITS["validation"])}
        if HOLDOUT_ON:
            ledger.holdout_guard(eid, PREREG)
            res["holdout"] = score(f, P, h, *SPLITS["holdout"])
            ok = all(res[k]["oos_r2"] > 0 and res[k]["clark_west"]["p_one_sided"] < 0.05
                     for k in ("validation", "holdout"))
            v = "SUPPORTED" if ok else "NOT SUPPORTED"
        else:
            r = res["validation"]
            v = ("PASSED VALIDATION (holdout pending)" if r["oos_r2"] > 0 and r["clark_west"]["p_one_sided"] < 0.05
                 else "NOT SUPPORTED (failed at validation stage; holdout not used)")
        last = f.dropna(subset=["analog"]).iloc[-1]
        res["latest_state_example"] = {"date": str(f.dropna(subset=["analog"]).index[-1].date()),
                                       "nearest_analogs": last["nearest_dates"]}
        record(eid, f"Historical analogs, horizon {h}m", PREREG, CODE, {"K": K, "h": h}, jsonable(res), v)
        txt = f"# {eid} — historical analog engine, {h}-month horizon\n\n**Verdict:** {v}\n\n"
        txt += "| window | n | OOS R² | Clark-West p | sign hit rate |\n|---|---|---|---|---|\n"
        for k in ("validation", "holdout"):
            if k in res:
                r = res[k]
                txt += f"| {k} | {r['n']} | {r['oos_r2']:+.4f} | {r['clark_west']['p_one_sided']:.3f} | {r['sign_hit_rate']:.3f} |\n"
        if h == 1:
            for k in ("validation", "holdout"):
                if k in res:
                    r = res[k]; d = r["sr_diff_vs_bh"]
                    txt += (f"\n{k}: long/cash rule Sharpe {r['strategy']['sharpe_ann']:.3f} vs buy-hold "
                            f"{r['buy_hold']['sharpe_ann']:.3f}; diff {d['sr_diff']:+.3f} "
                            f"[{d['ci95'][0]:+.3f}, {d['ci95'][1]:+.3f}]; in market {r['time_in_market']:.0%}.\n")
        print(write_report(eid, txt)); print(txt)
