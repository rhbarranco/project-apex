"""E006: pattern discovery engine v1. Broad search, false-discovery control, staged replication."""
import numpy as np
import pandas as pd
import statsmodels.api as sm
from scipy import stats as st

from common import HOLDOUT_ON, jsonable, ledger, panel, record, write_report, SPLITS
from apex import patterns

ID, PREREG, CODE = "E006", "E006_pattern_discovery.md", "experiments/e006_pattern_discovery.py"
HAC = {1: 3, 12: 18}


def targets(P):
    r = np.log1p(P["ret_total"])
    t1 = P["ret_total"].shift(-2)
    t12 = np.expm1(r[::-1].rolling(12, min_periods=12).sum()[::-1].shift(-2))
    return {1: t1, 12: t12}


def test(sig, y, a, b, lags):
    d = pd.concat([sig, y], axis=1).loc[a:b].dropna()
    if len(d) < 120 or d.iloc[:, 0].std() == 0:
        return None
    X = sm.add_constant(d.iloc[:, 0].to_numpy())
    m = sm.OLS(d.iloc[:, 1].to_numpy(), X).fit(cov_type="HAC", cov_kwds={"maxlags": lags})
    return {"n": int(len(d)), "beta": float(m.params[1]), "t": float(m.tvalues[1]),
            "p_two": float(m.pvalues[1])}


def bh(pvals, q):
    p = np.asarray(pvals); n = len(p); order = np.argsort(p)
    thresh = q * np.arange(1, n + 1) / n
    passed = p[order] <= thresh
    k = np.max(np.where(passed)[0]) + 1 if passed.any() else 0
    keep = np.zeros(n, bool); keep[order[:k]] = True
    return keep


def holm(pvals, alpha=0.05):
    p = np.asarray(pvals); n = len(p); order = np.argsort(p)
    keep = np.zeros(n, bool)
    for i, j in enumerate(order):
        if p[j] <= alpha / (n - i):
            keep[j] = True
        else:
            break
    return keep


def stage(rows, sigs, Y, a, b, prior=None):
    out = []
    for r in rows:
        res = test(sigs[r["signal"]], Y[r["h"]], a, b, HAC[r["h"]])
        if res is None:
            continue
        rr = dict(r, **res)
        if prior is not None:  # one-sided in the train direction
            rr["p_one_same_sign"] = float(1 - st.norm.cdf(np.sign(prior[(r["signal"], r["h"])]) * res["t"]))
        out.append(rr)
    return out


if __name__ == "__main__":
    P = panel()
    sigs = pd.concat([patterns.market_signals(P), patterns.calendar_signals(P.index)], axis=1)
    Y = targets(P)
    cands = [{"signal": s, "h": h} for s in sigs.columns for h in (1, 12)
             if not (s.startswith("cal_") and h == 12)]

    train = stage(cands, sigs, Y, *SPLITS["train"])
    keep = bh([r["p_two"] for r in train], 0.10)
    naive = sum(r["p_two"] < 0.05 for r in train)
    survivors = [r for r, k in zip(train, keep) if k]
    prior = {(r["signal"], r["h"]): r["t"] for r in survivors}

    val = stage(survivors, sigs, Y, *SPLITS["validation"], prior=prior)
    vkeep = holm([r["p_one_same_sign"] for r in val]) if val else []
    val_surv = [r for r, k in zip(val, vkeep) if k]

    res = {"n_tests": len(train), "naive_p05_in_train": int(naive),
           "expected_false_at_p05": round(0.05 * len(train), 1),
           "train_fdr_survivors": survivors, "validation_results": val,
           "validation_survivors": [f"{r['signal']}|h={r['h']}" for r in val_surv],
           "all_train_tests": train}
    if HOLDOUT_ON:
        ledger.holdout_guard(ID, PREREG)
        vprior = {(r["signal"], r["h"]): r["t"] for r in val_surv}
        ho = stage(val_surv, sigs, Y, SPLITS["holdout"][0], SPLITS["holdout"][1], prior=vprior)
        hkeep = holm([r["p_one_same_sign"] for r in ho]) if ho else []
        res["holdout_results"] = ho
        res["replicated"] = [f"{r['signal']}|h={r['h']}" for r, k in zip(ho, hkeep) if k]
        v = f"{len(res['replicated'])} pattern(s) replicated through holdout"
    else:
        v = f"{len(val_surv)} pattern(s) passed validation; holdout pending owner approval"
    record(ID, "Pattern discovery engine v1", PREREG, CODE,
           {"n_signals": sigs.shape[1], "fdr_q": 0.10, "horizons": [1, 12]}, jsonable(res), v)

    txt = (f"# E006 — Pattern discovery engine v1\n\n**Verdict:** {v}\n\n"
           f"Tests run on 1871–1949: **{len(train)}**. Passing a naive p < 0.05: **{naive}** "
           f"(about {0.05*len(train):.0f} would pass by pure chance). "
           f"Surviving false-discovery control (BH q=0.10): **{len(survivors)}**. "
           f"Replicating in 1950–1989 (same sign, Holm-corrected): **{len(val_surv)}**.\n\n"
           "## Train survivors and their validation result\n"
           "| signal | horizon | train t | validation t | validation p (same sign) | replicated |\n|---|---|---|---|---|---|\n")
    vmap = {(r["signal"], r["h"]): r for r in val}
    vs = {(r["signal"], r["h"]) for r in val_surv}
    for r in sorted(survivors, key=lambda x: x["p_two"]):
        vr = vmap.get((r["signal"], r["h"]))
        txt += (f"| {r['signal']} | {r['h']}m | {r['t']:+.2f} | "
                f"{vr['t']:+.2f} | {vr['p_one_same_sign']:.4f} | {'YES' if (r['signal'], r['h']) in vs else 'no'} |\n"
                if vr else f"| {r['signal']} | {r['h']}m | {r['t']:+.2f} | n/a | n/a | no |\n")
    txt += "\n## Ten strongest train results that did NOT survive FDR (the near misses)\n| signal | horizon | train t | p |\n|---|---|---|---|\n"
    fails = sorted([r for r, k in zip(train, keep) if not k], key=lambda x: x["p_two"])[:10]
    for r in fails:
        txt += f"| {r['signal']} | {r['h']}m | {r['t']:+.2f} | {r['p_two']:.4f} |\n"
    if "holdout_results" in res:
        txt += "\n## Holdout\n| signal | horizon | t | p (same sign) |\n|---|---|---|---|\n"
        for r in res["holdout_results"]:
            txt += f"| {r['signal']} | {r['h']}m | {r['t']:+.2f} | {r['p_one_same_sign']:.4f} |\n"
    print(write_report("E006_pattern_discovery", txt)); print(txt)
