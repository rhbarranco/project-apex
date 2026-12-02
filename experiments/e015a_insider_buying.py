"""E015a: insider open-market purchases (officers/directors, >= $25k, by filing date).

Pre-registration: prereg/E015_insider_and_congress.md (including the 2026-12-02 addendum).
Data: Financial Datasets insider trades (personal license, kept on Ryan's Mac, gitignored), and
Bigdata.com split-adjusted closes at quarterly formation dates for the 170-ticker universe.

Run modes: default = debug (train + validation, nothing recorded); APEX_RECORD=1 records the
validation stage; APEX_HOLDOUT=1 logs holdout access via ledger.holdout_guard and evaluates it.
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import (HOLDOUT_ON, ROOT, jsonable, ledger, record, stats,  # noqa: E402
                    write_report)

PREREG = "E015_insider_and_congress.md"
INSIDER = ROOT / "data/incoming/fd/insider_purchases.jsonl"
PRICES = ROOT / "data/raw/insider_prices_bigdata/20261202_quarterly_closes_170.csv"
MIN_VALUE = 25_000
MIN_STOCKS = 10
COST_ONE_WAY = 0.0010
NW_LAGS = 1
PERIODS = {"train": (2010, 2016), "validation": (2017, 2020), "holdout": (2021, 2026)}
BAD_SEC = ("preferred", "depositary", "note", "warrant", "option", "debenture", "unit")


def one_sided_p(t: float) -> float:
    return 0.5 * math.erfc(t / math.sqrt(2))


def load_signals() -> pd.DataFrame:
    rows = [json.loads(line) for line in INSIDER.open()]
    df = pd.DataFrame(rows)
    df = df[df.transaction_type == "Open market purchase"]
    officer_or_director = df.is_board_director.fillna(False).astype(bool) | \
        df.title.fillna("").str.strip().ne("")
    sec = df.security_title.fillna("").str.lower()
    common = ~sec.apply(lambda s: any(b in s for b in BAD_SEC))
    df = df[officer_or_director & common & (df.transaction_value >= MIN_VALUE)]
    df = df.assign(filing_date=pd.to_datetime(df.filing_date))
    # GOOG and GOOGL are one company; the price file keeps one line for it.
    df = df.assign(ticker=df.ticker.replace({"GOOG": "GOOGL"}))
    return df[["ticker", "filing_date", "transaction_value"]]


def load_prices() -> pd.DataFrame:
    p = pd.read_csv(PRICES)
    p["ticker"] = p.ticker.replace({"GOOG": "GOOGL"})
    wide = p.pivot_table(index="ym", columns="ticker", values="close", aggfunc="last").sort_index()
    dates = p.groupby("ym").date.max().reindex(wide.index)
    return wide, pd.to_datetime(dates)


def build(hold_q: int = 1) -> pd.DataFrame:
    sig = load_signals()
    wide, dates = load_prices()
    yms = list(wide.index)
    out, prev_w = [], pd.Series(dtype=float)
    for i in range(1, len(yms) - hold_q + 1):
        ym, end = yms[i], yms[i + hold_q] if i + hold_q < len(yms) else None
        if end is None:
            break
        f_date = dates[ym]
        start = f_date - pd.DateOffset(months=3)
        names = set(sig[(sig.filing_date > start) & (sig.filing_date < f_date)].ticker)
        r = (wide.loc[end] / wide.loc[ym] - 1).dropna()
        universe = r.index
        picks = sorted(names & set(universe))
        uni_ret = float(r.mean())
        if len(picks) < MIN_STOCKS:
            out.append({"ym": ym, "year": int(ym[:4]), "n": len(picks), "excess": np.nan,
                        "port": np.nan, "universe": uni_ret})
            prev_w = pd.Series(dtype=float)
            continue
        w = pd.Series(1 / len(picks), index=picks)
        turnover = w.subtract(prev_w, fill_value=0).abs().sum() + \
            (0 if hold_q > 1 else 0)  # entry/exit legs captured by the weight change
        port = float(r[picks].mean()) - COST_ONE_WAY * turnover
        out.append({"ym": ym, "year": int(ym[:4]), "n": len(picks), "excess": port - uni_ret,
                    "port": port, "universe": uni_ret})
        prev_w = w if hold_q == 1 else pd.Series(dtype=float)
    return pd.DataFrame(out)


def summarize(df: pd.DataFrame, lo: int, hi: int, lags: int) -> dict:
    d = df[(df.year >= lo) & (df.year <= hi)]
    x = d.excess.dropna()
    if len(x) < 4:
        return {"quarters": int(len(x)), "skipped": int(d.excess.isna().sum())}
    t = stats.newey_west_tstat(x, lags=lags)
    return {"quarters": int(len(x)), "skipped": int(d.excess.isna().sum()),
            "median_names": float(d.n.median()),
            "mean_excess_q": float(x.mean()), "ann_excess": float((1 + x.mean()) ** 4 - 1),
            "hit_rate": float((x > 0).mean()), "nw_t": t, "p_one_sided": one_sided_p(t)}


def main():
    q1 = build(1)
    q2 = build(2)
    names = ["train", "validation"] + (["holdout"] if HOLDOUT_ON else [])
    if HOLDOUT_ON:
        ledger.holdout_guard("E015a", PREREG, reason="validation passed; owner pre-approved")
    res = {k: summarize(q1, *PERIODS[k], NW_LAGS) for k in names}
    sec = {k: summarize(q2, *PERIODS[k], 2) for k in names}
    v = res["validation"]
    passed_val = v.get("mean_excess_q", -1) > 0 and v.get("p_one_sided", 1) < 0.05
    if HOLDOUT_ON:
        h = res["holdout"]
        passed = passed_val and h.get("mean_excess_q", -1) > 0 and h.get("p_one_sided", 1) < 0.05
        verdict = "SUPPORTED (holdout)" if passed else "NOT SUPPORTED (holdout)"
    else:
        verdict = "PASSED VALIDATION (holdout pending)" if passed_val else "NOT SUPPORTED (validation)"
    print(json.dumps(jsonable({"primary_3m": res, "secondary_6m": sec, "verdict": verdict}), indent=1))

    lines = ["# E015a: insider open-market purchases\n",
             f"Verdict: **{verdict}**\n",
             "Universe: 170 S&P 500 tickers (A to roughly E by company name; budget limit). "
             "Officer or director purchases of at least $25,000, by filing date, prior 3 months. "
             "Equal-weight, 3-month hold, minus equal-weight universe, net of 10 bps one-way.\n",
             "| period | quarters | skipped | median names | mean excess/qtr | annualized | hit rate | NW t | p (one-sided) |",
             "|---|---|---|---|---|---|---|---|---|"]
    for k, s in res.items():
        if "mean_excess_q" in s:
            lines.append(f"| {k} | {s['quarters']} | {s['skipped']} | {s['median_names']:.0f} | "
                         f"{s['mean_excess_q']:.4f} | {s['ann_excess']:.3f} | {s['hit_rate']:.2f} | "
                         f"{s['nw_t']:.2f} | {s['p_one_sided']:.3f} |")
        else:
            lines.append(f"| {k} | {s['quarters']} | {s['skipped']} | | | | | | |")
    lines += ["\nSecondary (6-month hold, overlapping, NW lag 2; not used for the verdict):\n",
              "| period | mean excess per 6m | NW t |", "|---|---|---|"]
    for k, s in sec.items():
        if "mean_excess_q" in s:
            lines.append(f"| {k} | {s['mean_excess_q']:.4f} | {s['nw_t']:.2f} |")
    lines.append("\nCaveats: current-constituent universe (survivorship bias favors both legs); "
                 "price returns only; partial universe reduces power.")
    rpt = write_report("E015a_insider_buying", "\n".join(lines) + "\n")
    record("E015a", "Insider open-market purchases, quarterly", PREREG,
           "experiments/e015a_insider_buying.py",
           {"min_value": MIN_VALUE, "min_stocks": MIN_STOCKS, "cost_one_way": COST_ONE_WAY,
            "universe_tickers": 170, "nw_lags": NW_LAGS},
           jsonable({"primary_3m": res, "secondary_6m": sec}), verdict,
           notes="Partial universe per prereg addendum. Insider data file is licensed and kept "
                 "on the owner's Mac; its sha256 is in the data manifest.")
    print(rpt)


if __name__ == "__main__":
    main()
