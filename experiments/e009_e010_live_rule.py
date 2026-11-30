"""E009 (live rule vs tested construction) and E010 (whipsaw buffers) on SPY 2000-2026.
Pre-registration: prereg/E009_E010_live_rule_and_buffers.md. Also computes the A7 base rate."""
import glob
import numpy as np
import pandas as pd

from common import HOLDOUT_ON, jsonable, ledger, record, stats, write_report, fmt_perf_table

PREREG, CODE = "E009_E010_live_rule_and_buffers.md", "experiments/e009_e010_live_rule.py"
COST = 5 / 1e4  # one-way, per unit of weight change

m = pd.read_csv("../data/raw/spy_monthly_bigdata/20261130_spy_monthly.csv")
m.index = pd.PeriodIndex(m["ym"], freq="M").to_timestamp()
# Real month-end-to-month-end total return (dividends paid in month added to price change)
m["ret"] = (m["me_close"] + m["div"]) / m["me_close"].shift(1) - 1
y = pd.read_csv(sorted(glob.glob("../data/raw/us_10y_yield_monthly/*.csv"))[-1], parse_dates=["Date"]).set_index("Date")["Rate"]
m["cash_lr"] = (y.reindex(m.index).ffill().shift(1) / 100 / 12)
m["cash0"] = 0.0
LAST_COMPLETE = m.index[-2]  # 2026-10; November 2026 return is known but next-month result is not
m = m.loc[:m.index[-1]]


def run(w, cash="cash0"):
    """w[t] = weight decided at end of month t, held during month t+1."""
    held = w.shift(1)
    df = pd.DataFrame({"w": held, "r": m["ret"], "c": m[cash]}).dropna()
    turn = df["w"].diff().abs().fillna(df["w"])
    df["net"] = df["w"] * df["r"] + (1 - df["w"]) * df["c"] - turn * COST
    df["turn"] = turn
    return df


sma_live = m["me_close"].rolling(10).mean()
live = (m["me_close"] >= sma_live).astype(float).where(sma_live.notna())
sma_avg = m["avg_close"].rolling(10).mean()
tested = (m["avg_close"] > sma_avg).astype(float).where(sma_avg.notna()).shift(1)  # one-month skip


def band(b):
    out, state = [], 1.0
    for c, s in zip(m["me_close"], sma_live):
        if np.isnan(s):
            out.append(np.nan); continue
        if state == 1.0 and c < s * (1 - b):
            state = 0.0
        elif state == 0.0 and c > s * (1 + b):
            state = 1.0
        out.append(state)
    return pd.Series(out, index=m.index)


ratio = m["me_close"] / sma_live
half = pd.Series(np.where(ratio > 1.02, 1.0, np.where(ratio < 0.98, 0.0, 0.5)), index=m.index).where(sma_live.notna())

start = max(x.first_valid_index() for x in (live, tested)) + pd.offsets.MonthBegin(1)
variants = {"B0_live": live, "B1_band1": band(0.01), "B2_band2": band(0.02), "H_half": half,
            "TESTED_E001_construction": tested, "buy_hold": pd.Series(1.0, index=m.index)}


def stats_for(name, w):
    df = run(w).loc[start:]
    df1 = run(w, "cash_lr").loc[start:]
    yrs = len(df) / 12
    switches = int((df["w"].diff().abs() > 0).sum())
    return df, {**stats.perf(df["net"]), "cash_longrate_sharpe": stats.perf(df1["net"])["sharpe_ann"],
                "cash_longrate_cagr": stats.perf(df1["net"])["cagr"],
                "switches": switches, "switches_per_year": round(switches / yrs, 2),
                "avg_weight": float(df["w"].mean())}


if __name__ == "__main__":
    if HOLDOUT_ON:
        ledger.holdout_guard("E009", PREREG)
        ledger.holdout_guard("E010", PREREG)
    res, nets = {}, {}
    for k, w in variants.items():
        nets[k], res[k] = stats_for(k, w)
    res["B0_vs_buy_hold"] = stats.bootstrap_sharpe_diff(nets["B0_live"]["net"], nets["buy_hold"]["net"])
    res["B0_vs_TESTED"] = stats.bootstrap_sharpe_diff(nets["B0_live"]["net"], nets["TESTED_E001_construction"]["net"])
    # E009 verdict
    e009_pass = (abs(res["B0_live"]["max_drawdown"]) < abs(res["buy_hold"]["max_drawdown"]) and
                 res["B0_live"]["sharpe_ann"] >= res["TESTED_E001_construction"]["sharpe_ann"] - 0.10)
    v9 = "PASS" if e009_pass else "FAIL"
    # E010 decision rule
    b0 = res["B0_live"]
    qual = [k for k in ("B1_band1", "B2_band2", "H_half")
            if res[k]["switches_per_year"] <= 0.7 * b0["switches_per_year"] and res[k]["sharpe_ann"] >= b0["sharpe_ann"] - 0.05]
    adopt = sorted(qual, key=lambda k: (res[k]["switches_per_year"], -res[k]["sharpe_ann"]))[0] if qual else "B0_live"
    v10 = f"ADOPT {adopt}" + ("" if qual else " (no variant qualified; keep base rule)")
    # A7 base rate
    up = (m["me_close"] > m["me_close"].shift(1)).loc["2000-02-01":LAST_COMPLETE]
    res["A7_base_rate_up_month"] = {"rate": float(up.mean()), "n": int(len(up)), "period": "2000-02 to 2026-10"}
    res["sample"] = {"start": str(start.date()), "end": str(m.index[-1].date())}
    record("E009", "Live rule implementation check", PREREG, CODE, {"cost_bps": 5},
           jsonable({k: res[k] for k in ("B0_live", "TESTED_E001_construction", "buy_hold", "B0_vs_buy_hold", "B0_vs_TESTED", "sample")}), v9)
    record("E010", "Whipsaw buffer variants", PREREG, CODE, {"qualifiers": qual},
           jsonable({k: res[k] for k in ("B0_live", "B1_band1", "B2_band2", "H_half", "sample", "A7_base_rate_up_month")}), v10)
    txt = (f"# E009 / E010 — live rule check and whipsaw buffers (SPY, {res['sample']['start'][:7]} to {res['sample']['end'][:7]})\n\n"
           f"**E009:** {v9}. **E010:** {v10}.\n\n"
           + fmt_perf_table({k: res[k] for k in variants}) +
           "\n| strategy | switches/yr | avg weight | Sharpe if cash earns 10y yield | CAGR if cash earns 10y yield |\n|---|---|---|---|---|\n"
           + "".join(f"| {k} | {res[k]['switches_per_year']} | {res[k]['avg_weight']:.2f} | {res[k]['cash_longrate_sharpe']:.3f} | {res[k]['cash_longrate_cagr']:.3%} |\n" for k in variants)
           + f"\nSharpe diff live vs buy-hold: {res['B0_vs_buy_hold']['sr_diff']:+.3f} [{res['B0_vs_buy_hold']['ci95'][0]:+.3f}, {res['B0_vs_buy_hold']['ci95'][1]:+.3f}]. "
           f"Live vs tested construction: {res['B0_vs_TESTED']['sr_diff']:+.3f} [{res['B0_vs_TESTED']['ci95'][0]:+.3f}, {res['B0_vs_TESTED']['ci95'][1]:+.3f}].\n\n"
           f"A7: up-month base rate (SPY month-end closes, {res['A7_base_rate_up_month']['period']}): "
           f"{res['A7_base_rate_up_month']['rate']:.1%} (n={res['A7_base_rate_up_month']['n']}).\n")
    print(write_report("E009_E010_live_rule", txt)); print(txt)
