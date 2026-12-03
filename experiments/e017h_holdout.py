"""E017H: one-time holdout test of the frozen E017 formula (decisions 1990-01 to 2023-04).

Pre-registration: prereg/E017H_holdout_frozen_formula.md. Owner approved 2026-12-03.
  python3 experiments/e017h_holdout.py --dry     # code check on 1970-1989 (already-seen era), no records
  APEX_HOLDOUT=1 python3 experiments/e017h_holdout.py
"""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import HOLDOUT_ON, ROOT, jsonable, ledger, panel, record, stats, write_report  # noqa: E402
from apex.discovery.expressions import Expr  # noqa: E402
from apex.discovery.validation import Scale, fit_expression, predict  # noqa: E402

PREREG = "E017H_holdout_frozen_formula.md"
MODEL = ROOT / "results/E017/frozen_model.json"
MODEL_SHA = "ccbe5159914fce4ded1355cde9580d53fa1245ec479f2a29f056d0e797f0bc1f"
COST = 0.0010
NW = 3


def load_model():
    raw = MODEL.read_bytes()
    if hashlib.sha256(raw).hexdigest() != MODEL_SHA:
        raise RuntimeError("frozen model changed")
    m = json.loads(raw)
    sc = Scale(**{k: np.asarray(v, float) for k, v in m["scaler"].items()})
    return m, Expr.from_json(m["ast"]), sc


def frame(p, feats, lo, hi):
    y = (p.ret_total - p.cash_longrate).shift(-2)
    held_ret, held_cash = p.ret_total.shift(-2), p.cash_longrate.shift(-2)
    d = p.loc[lo:hi]
    return (d[feats].to_numpy(float), y.loc[d.index].to_numpy(float), d.index,
            held_ret.loc[d.index], held_cash.loc[d.index])


def main(dry: bool):
    m, expr, sc = load_model()
    feats = m["feature_names"]
    p = panel()
    Xf, yf, _, _, _ = frame(p, feats, "1881-01-01", "1989-10-01")       # frozen fit sample
    train_mean = float(yf.mean())
    lo, hi = ("1970-01-01", "1989-10-01") if dry else ("1990-01-01", "2023-04-01")
    if not dry:
        if not HOLDOUT_ON:
            raise SystemExit("Holdout requires APEX_HOLDOUT=1 (owner approval recorded in prereg).")
        ledger.holdout_guard("E017H", PREREG)
    X, y, idx, held_ret, held_cash = frame(p, feats, lo, hi)
    assert np.isfinite(y).all(), "missing targets in evaluation window"
    f_frozen = pd.Series(predict(X, expr, sc, m["intercept"], m["slope"]), idx)
    actual, bench = pd.Series(y, idx), pd.Series(train_mean, idx)

    # Secondary (a): same form, intercept/slope/scaler refit on an expanding window each month,
    # using only rows whose label (t+2) has ended before the decision.
    Xa = p[feats].to_numpy(float)
    ya = (p.ret_total - p.cash_longrate).shift(-2).to_numpy(float)
    pos = {d: i for i, d in enumerate(p.index)}
    start = pos[pd.Timestamp("1881-01-01")]
    f_exp, b_exp = [], []
    for d in idx:
        i = pos[d]
        tr = np.arange(start, i - 2)                     # label of row j ends in month j+2 < month i
        s, a, b = fit_expression(Xa[tr], ya[tr], expr)
        f_exp.append(float(predict(Xa[[i]], expr, s, a, b)[0])); b_exp.append(float(ya[tr].mean()))
    f_exp, b_exp = pd.Series(f_exp, idx), pd.Series(b_exp, idx)

    # Secondary (b): long/cash rule on the frozen forecast; return realized in month t+2.
    w = (f_frozen > 0).astype(float)
    turnover = w.diff().abs().fillna(w.iloc[0])
    strat = w * held_ret + (1 - w) * held_cash - COST * turnover
    ex_s, ex_b = strat - held_cash, held_ret - held_cash
    perf = {"strategy": stats.perf(strat, held_cash), "buy_hold": stats.perf(held_ret, held_cash),
            "pct_months_invested": float(w.mean()), "switches": int(w.diff().abs().sum()),
            "sharpe_diff": stats.bootstrap_sharpe_diff(ex_s, ex_b, n_boot=5000)}

    # Secondary (c): by decade
    dec = {}
    for a, b in [("1990", "1999"), ("2000", "2009"), ("2010", "2019"), ("2020", "2023")]:
        sl = slice(f"{a}-01-01", f"{b}-12-31")
        if len(actual.loc[sl]):
            dec[f"{a}s"] = stats.oos_r2(actual.loc[sl], f_frozen.loc[sl], bench.loc[sl])

    res = {"window": [str(idx[0].date()), str(idx[-1].date())], "n": len(idx),
           "primary": {"oos_r2": stats.oos_r2(actual, f_frozen, bench),
                       **stats.clark_west(actual, f_frozen, bench, NW)},
           "expanding_refit": {"oos_r2": stats.oos_r2(actual, f_exp, b_exp),
                               **stats.clark_west(actual, f_exp, b_exp, NW)},
           "long_cash_rule": perf, "oos_r2_by_decade": dec, "frozen_train_mean": train_mean}
    pr = res["primary"]
    passed = pr["oos_r2"] > 0 and pr["p_one_sided"] < 0.05
    verdict = ("SUPPORTED (holdout)" if passed else "NOT SUPPORTED (holdout)") if not dry else "DRY RUN (1970-1989, seen era)"
    print(json.dumps(jsonable({"verdict": verdict, **res}), indent=1))
    if dry:
        return
    lp = perf
    L = ["# E017H: holdout test of the frozen E017 formula\n", f"Verdict: **{verdict}**\n",
         f"Formula `{m['formula']}`, frozen on 1881-1989 (sha256 {MODEL_SHA[:12]}). Decisions "
         f"{res['window'][0]} to {res['window'][1]} ({res['n']} months); target: excess return in month t+2.\n",
         f"Primary: out-of-sample R² {pr['oos_r2']:.4f}; Clark-West t {pr['cw_tstat']:.2f}, one-sided p {pr['p_one_sided']:.3f}.",
         f"Expanding refit (same form): R² {res['expanding_refit']['oos_r2']:.4f}, p {res['expanding_refit']['p_one_sided']:.3f}.",
         "By decade (R²): " + ", ".join(f"{k} {v:.3f}" for k, v in dec.items()),
         f"\nLong/cash rule: CAGR {lp['strategy']['cagr']:.3f} vs buy-and-hold {lp['buy_hold']['cagr']:.3f}; "
         f"Sharpe {lp['strategy']['sharpe_ann']:.2f} vs {lp['buy_hold']['sharpe_ann']:.2f}; max drawdown "
         f"{lp['strategy']['max_drawdown']:.3f} vs {lp['buy_hold']['max_drawdown']:.3f}; invested {lp['pct_months_invested']:.0%} of months; "
         f"Sharpe difference {lp['sharpe_diff']['sr_diff']:.2f} (p {lp['sharpe_diff']['p_diff_le_0']:.3f})."]
    write_report("E017H_holdout", "\n".join(L) + "\n")
    record("E017H", "Holdout test of frozen E017 symbolic formula", PREREG, "experiments/e017h_holdout.py",
           {"model_sha256": MODEL_SHA, "nw_lags": NW, "cost": COST}, jsonable(res), verdict,
           notes="One-time holdout access via ledger.holdout_guard; owner approved 2026-12-03.")
    print("\n".join(L))


if __name__ == "__main__":
    main(dry="--dry" in sys.argv)
