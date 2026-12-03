"""E017: bounded symbolic search for month t+2 S&P excess returns, 1881-1989, via the durable queue.

Pre-registration: prereg/E017_symbolic_search_monthly.md. Usage:
  APEX_RECORD=1 python3 experiments/e017_symbolic_search.py          # submit if new, then run/resume
"""
from __future__ import annotations

import hashlib
import json
import os
import resource
import sys
import time
from pathlib import Path

for k in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS"):
    os.environ.setdefault(k, "1")
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import ROOT, jsonable, panel, record, write_report  # noqa: E402
from apex import queue as Q  # noqa: E402
from apex.discovery.expressions import generate  # noqa: E402
from apex.discovery.validation import Scale, calibration, purged_fold, ridge_predict, search  # noqa: E402

JOB = "E017-symbolic-monthly-v1"
PREREG = "E017_symbolic_search_monthly.md"
FEATURES = ["f_mom1", "f_mom3", "f_mom6", "f_mom12", "f_sma10_gap", "f_vol12", "f_long_rate",
            "f_long_rate_chg12", "f_cape_pit", "f_log_cape_pit", "f_earn_yield_pit",
            "f_div_yield_pit", "f_infl12_pit"]
WINDOWS = [("1950-01-01", "1960-01-01"), ("1960-01-01", "1970-01-01"),
           ("1970-01-01", "1980-01-01"), ("1980-01-01", "1989-11-01")]
BUDGET, SEED, PENALTY, GAP = 4096, 20261203, 1e-4, 2
B, BLOCK, NULL_SEED, MIN_SHIFT = 199, 20, 17, 120
OUT = ROOT / "results" / "E017"


def dataset():
    p = panel()
    y_full = (p.ret_total - p.cash_longrate).shift(-2)            # month t+2 (one-month skip)
    d = p.loc["1881-01-01":"1989-10-01"]
    X = d[FEATURES].to_numpy(float)
    y = y_full.loc[d.index].to_numpy(float)
    decisions = d.index.to_numpy("datetime64[ns]")
    label_ends = (d.index + pd.DateOffset(months=3) - pd.Timedelta(days=1)).to_numpy("datetime64[ns]")
    assert np.isfinite(y).all() and label_ends.max() < np.datetime64("1990-01-01")
    folds = [purged_fold(decisions, label_ends, a, b, GAP) for a, b in WINDOWS]
    return X, y, decisions, folds


def _best(X, y, folds, exprs):
    r = search(X, y, exprs, folds, PENALTY, 64)
    return r


@Q.register("e017")
def runner(spec, step, done):
    X, y, decisions, folds = dataset()
    exprs = generate(X.shape[1], BUDGET, SEED)
    if step == "search":
        r = _best(X, y, folds, exprs)
        OUT.mkdir(parents=True, exist_ok=True)
        tmp = OUT / "candidate_ledger.jsonl.tmp"
        with tmp.open("w") as fh:
            for i, e in enumerate(exprs):
                fh.write(json.dumps({"candidate_id": i, "formula": e.text(FEATURES), "ast": e.json(),
                                     "nodes": e.size, "fold_relative_mse": r["scores"][i].tolist(),
                                     "objective": float(r["objective"][i]),
                                     "selected": i == r["winner"]}) + "\n")
        os.replace(tmp, OUT / "candidate_ledger.jsonl")
        w = r["winner"]
        return {"winner": w, "formula": exprs[w].text(FEATURES), "best_objective": float(r["objective"][w]),
                "winner_fold_rel_mse": r["scores"][w].tolist(),
                "n_beating_mean_all_folds": int((r["scores"] < 1).all(axis=1).sum()),
                "seconds": r["seconds"], "candidate_fold_fits": r["candidate_fold_fits"],
                "rows": len(y), "fold_sizes": [[len(a), len(b)] for a, b in folds],
                "ledger_sha256": hashlib.sha256((OUT / "candidate_ledger.jsonl").read_bytes()).hexdigest()}
    if step.startswith("null_"):
        blk = int(step.split("_")[1])
        n_rep = min(BLOCK, B - blk * BLOCK)
        rng = np.random.default_rng([NULL_SEED, blk])
        bests, shifts = [], []
        for _ in range(n_rep):
            k = int(rng.integers(MIN_SHIFT, len(y) - MIN_SHIFT))
            r = search(X, np.roll(y, k), exprs, folds, PENALTY, 64)
            bests.append(float(r["objective"][r["winner"]])); shifts.append(k)
        return {"block": blk, "best_objectives": bests, "shifts": shifts}
    if step == "baselines":
        out = {"ridge": [], "div_yield_ols": []}
        j = FEATURES.index("f_div_yield_pit")
        for tr, va in folds:
            base = np.mean((y[va] - y[tr].mean()) ** 2)
            pr = ridge_predict(X[tr], y[tr], X[va])
            out["ridge"].append(float(np.mean((y[va] - pr) ** 2) / base))
            s = Scale.fit(X[tr][:, [j]])
            zt, zv = s.transform(X[tr][:, [j]]), s.transform(X[va][:, [j]])
            a, b = calibration(zt, y[tr])
            out["div_yield_ols"].append(float(np.mean((y[va] - (a[0] + b[0] * zv[:, 0])) ** 2) / base))
        return out
    if step == "finalize":
        s = done["search"]["result"]
        nulls = [v for k, d in sorted(done.items()) if k.startswith("null_") for v in d["result"]["best_objectives"]]
        assert len(nulls) == B, len(nulls)
        obs = s["best_objective"]
        p = (1 + sum(n <= obs for n in nulls)) / (B + 1)
        base = done["baselines"]["result"]
        win = np.array(s["winner_fold_rel_mse"])
        crit = {"search_adjusted_p_lt_0.05": p < 0.05,
                "beats_mean": float(win.mean()) < 1,
                "beats_ridge": float(win.mean()) < float(np.mean(base["ridge"])),
                "beats_div_yield_ols": float(win.mean()) < float(np.mean(base["div_yield_ols"])),
                "below_1_in_3_of_4_folds": int((win < 1).sum()) >= 3}
        return {"p_search_adjusted": p, "observed_best_objective": obs,
                "null_quantiles": {q: float(np.quantile(nulls, q)) for q in (0.05, 0.5, 0.95)},
                "criteria": crit, "promote_to_holdout_candidate": all(crit.values())}
    raise ValueError(step)


def spec():
    steps = ["search"] + [f"null_{i:02d}" for i in range((B + BLOCK - 1) // BLOCK)] + ["baselines", "finalize"]
    return {"job_id": JOB, "kind": "e017", "hypothesis_family": "symbolic one-term, Shiller monthly, t+2 excess",
            "prereg": PREREG, "priority": 5, "seed": SEED,
            "budget": {"max_wall_seconds": 3000, "candidates": BUDGET, "null_replicates": B},
            "steps": steps, "expected_outputs": ["results/E017/candidate_ledger.jsonl", "queue checkpoints",
                                                 "reports/E017_symbolic_search*.md", "registry/experiments.jsonl"]}


def main():
    qu = Q.Queue()
    try:
        qu.get(JOB)
    except FileNotFoundError:
        qu.submit(spec())
    t0 = time.monotonic()
    r = qu.run(JOB)
    print(json.dumps(r))
    if r["state"] != "completed":
        return
    done = qu.done_steps(JOB)
    s, f, base = done["search"]["result"], done["finalize"]["result"], done["baselines"]["result"]
    rss = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss * 1024
    null_secs = sum(d["seconds"] for k, d in done.items() if k.startswith("null_"))
    resources = {"cpus": os.cpu_count(), "thread_caps": 1, "peak_rss_bytes": rss,
                 "search_seconds": s["seconds"], "null_seconds_total": null_secs,
                 "null_searches": B, "candidate_fold_fits_real": s["candidate_fold_fits"],
                 "candidate_fold_fits_total": s["candidate_fold_fits"] * (B + 1),
                 "fits_per_second_overall": s["candidate_fold_fits"] * (B + 1) / (s["seconds"] + null_secs),
                 "this_invocation_seconds": time.monotonic() - t0}
    verdict = "PASSED VALIDATION GATES (holdout candidate; owner approval needed)" if f["promote_to_holdout_candidate"] \
        else "NOT SUPPORTED (validation, search-adjusted)"
    L = [f"# E017: bounded symbolic search, monthly S&P excess return (t+2)\n", f"Verdict: **{verdict}**\n",
         f"Winner: `{s['formula']}`; objective {s['best_objective']:.4f} (1.0 = historical mean).",
         f"Fold relative MSE (1950s, 60s, 70s, 80s): {', '.join(f'{x:.3f}' for x in s['winner_fold_rel_mse'])}",
         f"Ridge: {', '.join(f'{x:.3f}' for x in base['ridge'])}; dividend-yield OLS: {', '.join(f'{x:.3f}' for x in base['div_yield_ols'])}",
         f"Candidates beating the mean in all 4 folds: {s['n_beating_mean_all_folds']} of {BUDGET}.",
         f"Full-search null (199 circular-shift reruns): median best objective {f['null_quantiles']['0.5']:.4f}, "
         f"5% {f['null_quantiles']['0.05']:.4f}; search-adjusted p = {f['p_search_adjusted']:.3f}.",
         f"Criteria: {json.dumps(f['criteria'])}",
         f"\nResources: {json.dumps(resources)}",
         f"\nCandidate ledger sha256 {s['ledger_sha256']} (results/E017/candidate_ledger.jsonl)."]
    write_report("E017_symbolic_search", "\n".join(L) + "\n")
    record("E017", "Bounded symbolic search, Shiller monthly t+2 excess return", PREREG,
           "experiments/e017_symbolic_search.py",
           {"budget": BUDGET, "seed": SEED, "penalty": PENALTY, "windows": WINDOWS, "B": B, "features": FEATURES},
           jsonable({"search": {k: v for k, v in s.items()}, "baselines": base, "final": f, "resources": resources}),
           verdict, notes="Upstream grammar hashes in apex/discovery/__init__.py. 1950-1989 is Apex's validation era "
                          "(previously viewed); 1990+ holdout untouched.")
    print("\n".join(L))


if __name__ == "__main__":
    main()
