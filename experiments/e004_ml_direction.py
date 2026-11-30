"""E004: walk-forward ML classifiers for next-tradable-month direction."""
import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from common import (HOLDOUT_ON, backtest, jsonable, ledger, panel, record, stats, write_report,
                    SPLITS)

PREREG, CODE = "E004_ml_direction.md", "experiments/e004_ml_direction.py"
FEATS = ["f_mom1", "f_mom3", "f_mom6", "f_mom12", "f_sma10_gap", "f_vol12", "f_long_rate",
         "f_long_rate_chg12", "f_log_cape_pit"]
MODELS = {
    "E004a_logit": lambda: make_pipeline(StandardScaler(), LogisticRegression(C=1.0, max_iter=1000)),
    "E004b_gbm": lambda: HistGradientBoostingClassifier(max_depth=3, learning_rate=0.05, max_iter=200,
                                                        early_stopping=False, random_state=0),
}


def walk_forward(P: pd.DataFrame, make_model, end: str) -> pd.DataFrame:
    y = (P["ret_total"].shift(-2) > 0).astype(float).where(P["ret_total"].shift(-2).notna())
    X = P[FEATS]
    idx = P.index
    preds = []
    for year in range(1950, pd.Timestamp(end).year + 1):
        t0 = pd.Timestamp(f"{year}-01-01")
        i0 = idx.get_loc(t0)
        train_idx = idx[: i0 - 1]               # rows s <= t0-2: label (month s+2) known by t0
        tr = pd.concat([X.loc[train_idx], y.loc[train_idx]], axis=1).dropna()
        m = make_model().fit(tr[FEATS], tr.iloc[:, -1])
        block = X.loc[t0: min(pd.Timestamp(f"{year}-12-01"), pd.Timestamp(end))].dropna()
        p = m.predict_proba(block)[:, 1]
        clim = tr.iloc[:, -1].mean()
        preds.append(pd.DataFrame({"p": p, "clim": clim, "y": y.loc[block.index]}, index=block.index))
    return pd.concat(preds)


def bss_boot(d: pd.DataFrame, n_boot=2000, block=12, seed=3) -> dict:
    a = d[["p", "clim", "y"]].to_numpy()
    rng = np.random.default_rng(seed)

    def bss(z):
        return 1 - ((z[:, 0] - z[:, 2]) ** 2).mean() / ((z[:, 1] - z[:, 2]) ** 2).mean()

    draws = [bss(a[stats.stationary_bootstrap_idx(len(a), block, rng)]) for _ in range(n_boot)]
    return {"bss": float(bss(a)), "ci95": [float(np.quantile(draws, .025)), float(np.quantile(draws, .975))]}


def evaluate(P, preds, a, b):
    d = preds.loc[a:b].dropna()
    w = (preds["p"] > 0.5).astype(float).reindex(P.index)
    strat = backtest.slice_period(backtest.run(w, P["ret_total"], P["cash_zero"]), a, b)
    bh = backtest.slice_period(backtest.run(pd.Series(1.0, index=P.index).where(w.notna()),
                                            P["ret_total"], P["cash_zero"]), a, b)
    return {"n": int(len(d)), "brier_model": stats.brier(d.p, d.y), "brier_clim": stats.brier(d.clim, d.y),
            "brier_skill": bss_boot(d), "auc": float(roc_auc_score(d.y, d.p)),
            "base_rate_up": float(d.y.mean()), "time_in_market": float(strat["w"].mean()),
            "strategy": stats.perf(strat["net"]), "buy_hold": stats.perf(bh["net"]),
            "sr_diff_vs_bh": stats.bootstrap_sharpe_diff(strat["net"], bh["net"])}


if __name__ == "__main__":
    P = panel()
    end = SPLITS["holdout"][1] if HOLDOUT_ON else SPLITS["validation"][1]
    end = str((pd.Timestamp(end) - pd.DateOffset(months=2)).date())  # last month with a known label
    import sys
    only = sys.argv[1:] or list(MODELS)  # lets a single model be run, e.g. to resume an interrupted run
    for mid, mk in MODELS.items():
        if mid not in only:
            continue
        preds = walk_forward(P, mk, end)
        res = {"validation": evaluate(P, preds, *SPLITS["validation"])}
        if HOLDOUT_ON:
            ledger.holdout_guard(mid, PREREG)
            res["holdout"] = evaluate(P, preds, SPLITS["holdout"][0], end)
            ok = all(res[k]["brier_skill"]["ci95"][0] > 0 for k in ("validation", "holdout"))
            v = "SUPPORTED" if ok else "NOT SUPPORTED"
            if not ok and res["holdout"]["sr_diff_vs_bh"]["ci95"][0] > 0:
                v += " (but trading secondary passed)"
        else:
            v = "DEBUG (holdout not evaluated)"
        record(mid, f"Walk-forward {mid} next-month direction", PREREG, CODE,
               {"features": FEATS, "refit": "annual, expanding", "threshold": 0.5}, jsonable(res), v)
        txt = f"# {mid} — walk-forward next-month direction\n\n**Verdict:** {v}\n\n"
        txt += "| window | n | Brier model | Brier climatology | Brier skill [95% CI] | AUC | strat Sharpe | B&H Sharpe | SR diff [95% CI] |\n|---|---|---|---|---|---|---|---|---|\n"
        for k, r in res.items():
            bs, sd = r["brier_skill"], r["sr_diff_vs_bh"]
            txt += (f"| {k} | {r['n']} | {r['brier_model']:.4f} | {r['brier_clim']:.4f} | "
                    f"{bs['bss']:+.4f} [{bs['ci95'][0]:+.4f}, {bs['ci95'][1]:+.4f}] | {r['auc']:.3f} | "
                    f"{r['strategy']['sharpe_ann']:.3f} | {r['buy_hold']['sharpe_ann']:.3f} | "
                    f"{sd['sr_diff']:+.3f} [{sd['ci95'][0]:+.3f}, {sd['ci95'][1]:+.3f}] |\n")
        print(write_report(mid, txt))
        print(txt)
