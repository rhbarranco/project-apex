"""E001 (SMA10, Faber 2007) and E002 (12m TSMOM, Moskowitz-Ooi-Pedersen 2012)."""
import sys

import pandas as pd

from common import (HOLDOUT_ON, backtest, jsonable, ledger, panel, periods, record, stats,
                    write_report, fmt_perf_table)

PREREG, CODE = "E001_E002_trend_rules.md", "experiments/e001_e002_trend_rules.py"

RULES = {
    "E001": {"name": "SMA10 trend", "post_pub": "2007-01-01",
             "weights": lambda p: (p["price"] > p["price"].rolling(10).mean()).astype(float)
             .where(p["price"].rolling(10).mean().notna())},
    "E002": {"name": "12m TSMOM", "post_pub": "2012-01-01",
             "weights": lambda p: (p["f_mom12"] > 0).astype(float).where(p["f_mom12"].notna())},
}


def evaluate(eid: str, P: pd.DataFrame) -> dict:
    rule = RULES[eid]
    w = rule["weights"](P)
    # Benchmark starts on the same date as the rule (after its warm-up), so periods align.
    bh = backtest.run(pd.Series(1.0, index=P.index).where(w.notna()), P["ret_total"], P["cash_zero"])
    s0 = backtest.run(w, P["ret_total"], P["cash_zero"])
    s1 = backtest.run(w, P["ret_total"], P["cash_longrate"])
    per = periods(HOLDOUT_ON)
    if HOLDOUT_ON:
        ledger.holdout_guard(eid, PREREG)
        per["post_publication"] = (rule["post_pub"], per["holdout"][1])
    out = {}
    for name, (a, b) in per.items():
        sl = lambda df: backtest.slice_period(df, a, b)
        out[name] = {
            "buy_hold": stats.perf(sl(bh)["net"]),
            "rule_cash0": stats.perf(sl(s0)["net"]),
            "rule_cash_longrate": stats.perf(sl(s1)["net"]),
            "time_in_market": float(sl(s0)["w"].mean()),
            "annual_turnover": float(sl(s0)["turnover"].sum() / (len(sl(s0)) / 12)),
            "sr_diff_vs_bh_cash0": stats.bootstrap_sharpe_diff(sl(s0)["net"], sl(bh)["net"]),
        }
    return out


def verdict(res: dict) -> str:
    if "holdout" not in res:
        return "DEBUG (holdout not evaluated)"
    h = res["holdout"]
    primary = h["sr_diff_vs_bh_cash0"]["ci95"][0] > 0
    secondary = abs(h["rule_cash0"]["max_drawdown"]) < abs(h["buy_hold"]["max_drawdown"])
    if primary:
        return "SUPPORTED"
    return "MIXED (drawdown reduced; Sharpe advantage not significant)" if secondary else "NOT SUPPORTED"


if __name__ == "__main__":
    P = panel()
    for eid in (sys.argv[1:] or RULES):
        res = evaluate(eid, P)
        v = verdict(res)
        record(eid, f"{RULES[eid]['name']} vs buy-and-hold", PREREG, CODE,
               {"skip": 1, "costs": "era schedule", "post_pub_start": RULES[eid]["post_pub"]},
               jsonable(res), v)
        txt = f"# {eid} — {RULES[eid]['name']} vs buy-and-hold (S&P composite, total return)\n\n**Verdict:** {v}\n\n"
        for per, r in res.items():
            d = r["sr_diff_vs_bh_cash0"]
            txt += f"## {per}\n" + fmt_perf_table({k: r[k] for k in ("buy_hold", "rule_cash0", "rule_cash_longrate")})
            txt += (f"\nTime in market {r['time_in_market']:.0%}; annual turnover {r['annual_turnover']:.2f}x. "
                    f"Sharpe difference (rule, cash=0) minus buy-hold: {d['sr_diff']:+.3f}, "
                    f"95% block-bootstrap CI [{d['ci95'][0]:+.3f}, {d['ci95'][1]:+.3f}].\n\n")
        print(write_report(f"{eid}_{RULES[eid]['name'].replace(' ', '_')}", txt))
        print(txt)
