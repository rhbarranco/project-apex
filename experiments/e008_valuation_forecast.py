"""E008: valuation (CAPE, dividend yield) as an out-of-sample 12-month forecast and allocation rule."""
import numpy as np
import pandas as pd

from common import (HOLDOUT_ON, backtest, jsonable, ledger, panel, record, stats, write_report,
                    fmt_perf_table, SPLITS)

ID, PREREG, CODE = "E008", "E008_valuation_forecast.md", "experiments/e008_valuation_forecast.py"
GAP, MIN_PAIRS = 14, 240
HOLDOUT_END = "2022-05-01"


def target(P):
    r = np.log1p(P["ret_total"])
    return np.expm1(r[::-1].rolling(12, min_periods=12).sum()[::-1].shift(-2))


def forecasts(P):
    y = target(P)
    X = {"M1_cape": P["f_log_cape_pit"], "M2_divyield": P["f_div_yield_pit"]}
    rows = []
    for i in range(len(P)):
        last = i - GAP
        if last < 0:
            continue
        row = {"date": P.index[i], "actual": y.iloc[i]}
        ok = True
        for name, x in X.items():
            if np.isnan(x.iloc[i]):
                ok = False; break
            h = pd.DataFrame({"x": x.iloc[:last + 1], "y": y.iloc[:last + 1]}).dropna()
            if len(h) < MIN_PAIRS:
                ok = False; break
            b, a = np.polyfit(h["x"], h["y"], 1)
            row[name] = a + b * x.iloc[i]
            row["bench"] = h["y"].mean()
        if ok:
            row["MC"] = (row["M1_cape"] + row["M2_divyield"]) / 2
            rows.append(row)
    return pd.DataFrame(rows).set_index("date")


def skill(f, a, b):
    s = f.loc[a:b].dropna(subset=["actual"])
    out = {"n": int(len(s)), "first": str(s.index[0].date()), "last": str(s.index[-1].date())}
    for m in ("M1_cape", "M2_divyield", "MC"):
        out[m] = {"oos_r2": stats.oos_r2(s.actual, s[m], s.bench),
                  "clark_west": stats.clark_west(s.actual, s[m], s.bench, nw_lags=18)}
    return out


def allocation(P, f, a, b):
    w = pd.Series(np.where(f["MC"] >= f["bench"], 1.0, 0.5), index=f.index).reindex(P.index)
    s0 = backtest.run(w, P["ret_total"], P["cash_zero"])
    s1 = backtest.run(w, P["ret_total"], P["cash_longrate"])
    bh = backtest.run(pd.Series(1.0, index=P.index).where(w.notna()), P["ret_total"], P["cash_zero"])
    m = P["price"].rolling(10).mean()
    tr = backtest.run((P["price"] > m).astype(float).where(m.notna() & w.notna()), P["ret_total"], P["cash_zero"])
    sl = lambda df: backtest.slice_period(df, a, b)
    return {"buy_hold": stats.perf(sl(bh)["net"]), "valuation_rule_cash0": stats.perf(sl(s0)["net"]),
            "valuation_rule_cash_longrate": stats.perf(sl(s1)["net"]), "sma10_reference": stats.perf(sl(tr)["net"]),
            "share_months_at_50pct": float((sl(s0)["w"] < 1).mean()),
            "sr_diff_vs_bh": stats.bootstrap_sharpe_diff(sl(s0)["net"], sl(bh)["net"])}


if __name__ == "__main__":
    P = panel()
    f = forecasts(P)
    res = {"validation": {"skill": skill(f, *SPLITS["validation"]),
                          "allocation": allocation(P, f, *SPLITS["validation"])}}
    if HOLDOUT_ON:
        ledger.holdout_guard(ID, PREREG)
        res["holdout"] = {"skill": skill(f, SPLITS["holdout"][0], HOLDOUT_END),
                          "allocation": allocation(P, f, *SPLITS["holdout"])}
        h1 = all(res[k]["skill"]["MC"]["oos_r2"] > 0 and res[k]["skill"]["MC"]["clark_west"]["p_one_sided"] < 0.05
                 for k in ("validation", "holdout"))
        h2 = res["holdout"]["allocation"]["sr_diff_vs_bh"]["ci95"][0] > 0
        v = f"H1 forecast skill: {'SUPPORTED' if h1 else 'NOT SUPPORTED'}; H2 allocation beats buy-and-hold: {'SUPPORTED' if h2 else 'NOT SUPPORTED'}"
    else:
        v = "DEBUG (holdout not evaluated)"
    record(ID, "Valuation forecast and allocation", PREREG, CODE,
           {"gap": GAP, "min_pairs": MIN_PAIRS, "rule": "1.0 if MC>=mean else 0.5"}, jsonable(res), v)
    txt = f"# E008 — Valuation as a 12-month forecast and allocation rule\n\n**Verdict:** {v}\n\n## Forecast skill (out-of-sample R² vs historical mean)\n"
    txt += "| window | model | OOS R² | Clark-West p |\n|---|---|---|---|\n"
    for k in ("validation", "holdout"):
        if k in res:
            sk = res[k]["skill"]
            for m in ("M1_cape", "M2_divyield", "MC"):
                txt += f"| {k} ({sk['first'][:7]}–{sk['last'][:7]}) | {m} | {sk[m]['oos_r2']:+.3f} | {sk[m]['clark_west']['p_one_sided']:.3f} |\n"
    for k in ("validation", "holdout"):
        if k in res:
            al = res[k]["allocation"]; d = al["sr_diff_vs_bh"]
            txt += f"\n## Allocation rule, {k}\n" + fmt_perf_table({x: al[x] for x in ("buy_hold", "valuation_rule_cash0", "valuation_rule_cash_longrate", "sma10_reference")})
            txt += (f"\nMonths at 50% equity: {al['share_months_at_50pct']:.0%}. Sharpe diff vs buy-hold "
                    f"{d['sr_diff']:+.3f} [{d['ci95'][0]:+.3f}, {d['ci95'][1]:+.3f}].\n")
    print(write_report("E008_valuation_forecast", txt)); print(txt)
