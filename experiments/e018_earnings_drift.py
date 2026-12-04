"""E018: earnings surprise drift (PEAD), current S&P 500 stocks, monthly.

Pre-registration: prereg/E018_earnings_surprise_drift.md.
Modes: default debug (train + validation); APEX_RECORD=1 records validation; APEX_HOLDOUT=1 holdout.
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import HOLDOUT_ON, ROOT, jsonable, ledger, record, stats, write_report  # noqa: E402

PREREG = "E018_earnings_surprise_drift.md"
D = ROOT / "data/raw/e018_bigdata"
PERIODS = {"train": ("2001-01", "2012-12"), "validation": ("2013-01", "2019-12"), "holdout": ("2020-01", "2026-11")}
MIN_LEG, MIN_PRICE, COST, NW = 10, 5.0, 0.0010, 3


def p_one(t):
    return 0.5 * math.erfc(t / math.sqrt(2))


def load():
    P = pd.read_csv(D / "20261204_monthend_closes_spy499.csv", dtype={"rp_entity_id": str})
    close = P.pivot(index="ym", columns="rp_entity_id", values="close").sort_index()
    me_date = pd.to_datetime(P.groupby("ym").date.max()).reindex(close.index)
    E = pd.read_csv(D / "20261204_earnings_history_spy499.csv", dtype={"rp_entity_id": str})
    E = E.dropna(subset=["eps_actual", "eps_estimated", "reporting_date"])
    E["d"] = pd.to_datetime(E.reporting_date)
    E["ym"] = E.d.dt.strftime("%Y-%m")
    E = E[E.ym.isin(close.index)]
    E = E[E.d < E.ym.map(me_date)]                       # strictly before the month's last trading day
    E = E.sort_values("d").groupby(["rp_entity_id", "ym"]).tail(1)
    return close, E


def build(hold: int = 1):
    close, E = load()
    yms = list(close.index)
    pos = {y: i for i, y in enumerate(yms)}
    rows = []
    for t in yms[1:len(yms) - hold]:
        i = pos[t]
        prev, now, fut = close.iloc[i - 1], close.iloc[i], close.iloc[i + hold]
        r = (fut / now - 1).dropna()
        ev = E[E.ym == t]
        ev = ev[ev.rp_entity_id.isin(r.index)]
        pp = prev.reindex(ev.rp_entity_id).to_numpy()
        ev = ev.assign(p_prev=pp)
        ev = ev[(ev.p_prev >= MIN_PRICE)]
        ev = ev.assign(sue=(ev.eps_actual - ev.eps_estimated) / ev.p_prev)
        hold_ym = yms[i + 1]
        if len(ev) < 5 * MIN_LEG:
            rows.append({"hold": hold_ym, "n_events": len(ev), "ls": np.nan, "lo": np.nan})
            continue
        pct = ev.sue.rank(pct=True, method="first")
        top, bot = ev[pct > 0.8].rp_entity_id, ev[pct <= 0.2].rp_entity_id
        rt, rb, ru = r[top].mean(), r[bot].mean(), r.mean()
        rows.append({"hold": hold_ym, "n_events": len(ev), "n_top": len(top), "n_bot": len(bot),
                     "ls": rt - rb - 4 * COST, "lo": rt - ru - 2 * COST, "top": rt, "bot": rb, "uni": ru,
                     "top_names": ",".join(sorted(top.map(lambda x: x)))})
    return pd.DataFrame(rows).set_index("hold")


def summarize(df, lo, hi, col, lags):
    x = df.loc[lo:hi, col].dropna()
    n_skip = int(df.loc[lo:hi, col].isna().sum())
    if len(x) < 12:
        return {"months": len(x), "skipped": n_skip}
    t = stats.newey_west_tstat(x, lags=lags)
    return {"months": len(x), "skipped": n_skip, "mean_monthly": float(x.mean()),
            "ann": float((1 + x.mean()) ** 12 - 1), "hit_rate": float((x > 0).mean()),
            "nw_t": t, "p_one_sided": p_one(t)}


def main():
    m1, m3 = build(1), build(3)
    names = ["train", "validation"] + (["holdout"] if HOLDOUT_ON else [])
    if HOLDOUT_ON:
        ledger.holdout_guard("E018", PREREG, reason="")
    res = {k: {"long_short": summarize(m1, *PERIODS[k], "ls", NW),
               "long_only_vs_universe": summarize(m1, *PERIODS[k], "lo", NW),
               "long_short_3m_hold": summarize(m3, *PERIODS[k], "ls", 3)} for k in names}
    v = res["validation"]["long_short"]
    pv = v.get("mean_monthly", -1) > 0 and v.get("p_one_sided", 1) < 0.05
    if HOLDOUT_ON:
        h = res["holdout"]["long_short"]
        ok = pv and h.get("mean_monthly", -1) > 0 and h.get("p_one_sided", 1) < 0.05
        verdict = "SUPPORTED (holdout)" if ok else "NOT SUPPORTED (holdout)"
    else:
        verdict = "PASSED VALIDATION (holdout pending)" if pv else "NOT SUPPORTED (validation)"
    print(json.dumps(jsonable({"verdict": verdict, "results": res,
                               "median_events": float(m1.n_events.median())}), indent=1))
    L = ["# E018: earnings surprise drift (S&P 500, monthly)\n", f"Verdict: **{verdict}**\n",
         "Long top-quintile surprise, short bottom quintile among the month's reporters; hold one month; "
         "40 bps monthly cost. Universe: today's S&P 500 (survivorship-biased).\n",
         "| period | version | months | mean/month | annualized | hit rate | NW t | p |", "|---|---|---|---|---|---|---|---|"]
    for k, r in res.items():
        for ver, s in r.items():
            if "mean_monthly" in s:
                L.append(f"| {k} | {ver} | {s['months']} | {s['mean_monthly']:.4f} | {s['ann']:.3f} | "
                         f"{s['hit_rate']:.2f} | {s['nw_t']:.2f} | {s['p_one_sided']:.3f} |")
    L.append(f"\nMedian reporting firms per month: {m1.n_events.median():.0f} (quarter-end months are thin).")
    write_report("E018_earnings_drift", "\n".join(L) + "\n")
    record("E018", "Earnings surprise drift, S&P 500, monthly long-short", PREREG,
           "experiments/e018_earnings_drift.py",
           {"min_leg": MIN_LEG, "min_price": MIN_PRICE, "cost_one_way": COST, "nw_lags": NW},
           jsonable(res), verdict, notes="Bigdata.com earnings_history and month-end closes; current constituents.")


if __name__ == "__main__":
    main()
