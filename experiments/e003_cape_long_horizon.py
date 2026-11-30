"""E003: point-in-time CAPE -> 10-year real return, expanding-window out-of-sample."""
import numpy as np
import pandas as pd

from common import HOLDOUT_ON, jsonable, ledger, panel, record, stats, write_report, SPLITS
from apex.data.shiller import forward_real_return

ID, PREREG, CODE = "E003", "E003_cape_long_horizon.md", "experiments/e003_cape_long_horizon.py"
H, SKIP, MIN_PAIRS = 120, 1, 360


def run():
    P = panel()
    y = forward_real_return(P, H, SKIP)
    x = P["f_log_cape_pit"]
    pos = {t: i for i, t in enumerate(P.index)}
    rows = []
    for t in P.index:
        i = pos[t]
        last_pair = i - (H + 1 + SKIP)          # outcome of pair s realized at s+1+SKIP+H-1 <= i-1
        if last_pair < 0 or np.isnan(x.iloc[i]):
            continue
        hist = pd.DataFrame({"x": x.iloc[:last_pair + 1], "y": y.iloc[:last_pair + 1]}).dropna()
        if len(hist) < MIN_PAIRS:
            continue
        b, a = np.polyfit(hist["x"], hist["y"], 1)
        rows.append({"date": t, "model": a + b * x.iloc[i], "bench": hist["y"].mean(),
                     "slope": b, "actual": y.iloc[i]})
    f = pd.DataFrame(rows).set_index("date")
    return P, f, y, x


def score(f, a, b):
    s = f.loc[a:b].dropna(subset=["actual"])
    if len(s) == 0:
        return None
    return {"origins": int(len(s)), "first": str(s.index[0].date()), "last": str(s.index[-1].date()),
            "oos_r2": stats.oos_r2(s["actual"], s["model"], s["bench"]),
            "rmse_model": float(np.sqrt(((s.actual - s.model) ** 2).mean())),
            "rmse_bench": float(np.sqrt(((s.actual - s.bench) ** 2).mean())),
            "clark_west": stats.clark_west(s["actual"], s["model"], s["bench"], nw_lags=H),
            "approx_independent_obs": round(len(s) / H, 1)}


if __name__ == "__main__":
    P, f, y, x = run()
    res = {"pre_validation_oos": score(f, "1900-01-01", "1949-12-01"),
           "validation": score(f, *SPLITS["validation"])}
    if HOLDOUT_ON:
        ledger.holdout_guard(ID, PREREG)
        res["holdout"] = score(f, SPLITS["holdout"][0], "2013-05-01")
    full = pd.DataFrame({"x": x, "y": y}).dropna()
    b, a = np.polyfit(full["x"], full["y"], 1)
    res["full_sample_descriptive"] = {"slope_per_log_cape": float(b), "n": int(len(full)),
                                      "note": "In-sample; for description only, not evidence."}
    res["slope_stability"] = {str(k.year): float(v) for k, v in f["slope"].resample("10YS").first().items()}
    if "holdout" in res:
        ok = res["validation"]["oos_r2"] > 0 and res["holdout"]["oos_r2"] > 0
        v = "SUPPORTED (OOS R2 > 0 in both)" if ok else "NOT SUPPORTED"
        if ok and min(res["validation"]["clark_west"]["p_one_sided"], res["holdout"]["clark_west"]["p_one_sided"]) > 0.05:
            v += "; not statistically significant given ~1 independent observation per decade"
    else:
        v = "DEBUG (holdout not evaluated)"
    record(ID, "PIT CAPE forecasts 10y real returns", PREREG, CODE,
           {"horizon_m": H, "skip": SKIP, "min_pairs": MIN_PAIRS}, jsonable(res), v)
    txt = f"# E003 — PIT CAPE vs 10-year real total returns (expanding OOS)\n\n**Verdict:** {v}\n\n"
    txt += "| window | origins | OOS R² | RMSE model | RMSE hist. mean | Clark-West p | ~indep. obs |\n|---|---|---|---|---|---|---|\n"
    for k in ("pre_validation_oos", "validation", "holdout"):
        r = res.get(k)
        if r:
            txt += (f"| {k} ({r['first'][:7]}–{r['last'][:7]}) | {r['origins']} | {r['oos_r2']:.3f} | "
                    f"{r['rmse_model']:.4f} | {r['rmse_bench']:.4f} | {r['clark_west']['p_one_sided']:.3f} | "
                    f"{r['approx_independent_obs']} |\n")
    txt += ("\nCaution: Clark-West p-values use Newey-West with 120 lags on overlapping 10-year outcomes. "
            "With only a handful of independent decades, HAC standard errors are badly sized and these "
            "p-values overstate confidence. Treat OOS R² sign and stability as the evidence, not p.\n")
    txt += f"\nFull-sample (descriptive) slope: {b:.4f} annualized real return per unit log CAPE.\n"
    txt += f"\nExpanding-window slope by decade of forecast origin: {res['slope_stability']}\n"
    print(write_report("E003_cape_long_horizon", txt))
    print(txt)
