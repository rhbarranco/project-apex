"""Project-level multiple-testing audit: Deflated Sharpe Ratio for every strategy evaluated
on the holdout, using the TOTAL number of strategy configurations tried in the project."""
import numpy as np

from common import ledger, stats, write_report, HOLDOUT_ON

# Every distinct trading configuration that produced a P&L anywhere in the project so far,
# including ones we discarded. Update this count whenever a new variant is run.
TRIALS = {
    "E000 SMA10 skip0": "train", "E000 SMA10 skip1": "train",
    "E001 SMA10 cash0": "all", "E001 SMA10 cash_longrate": "all",
    "E002 TSMOM cash0": "all", "E002 TSMOM cash_longrate": "all",
    "E004a logit long/cash": "all", "E004b gbm long/cash": "all",
    "E005a volmanaged cap1.0": "train+validation", "E005b volmanaged cap1.5": "train+validation",
    "E007a analog long/cash": "validation",
    "E008 valuation 100/50 allocation": "all",
    "E009 live month-end rule": "2000-2026", "E009 tested construction on SPY": "2000-2026",
    "E010 band 1%": "2000-2026", "E010 band 2% (adopted)": "2000-2026", "E010 half-step": "2000-2026",
    "E011 weekly sector rotation": "train+validation", "E012 sector reversal 4w": "all",
    "E013 news sentiment": "train+validation", "E014 13F fund flows": "train+validation",
    "E015a insider buying 3m": "train+validation", "E015a insider buying 6m (secondary)": "train+validation",
    "E016 multi-asset dual momentum top3": "train+validation",
    "E018 earnings surprise drift long-short": "train+validation",
    "E017 symbolic one-term search (4096 formulas, one family; full-search null B=199)": "train+validation",
}
# E006 tests (95 signal-horizon regressions) are controlled separately by BH-FDR and Holm inside E006.

if __name__ == "__main__":
    assert HOLDOUT_ON, "Run with APEX_HOLDOUT=1 after the experiments are officially recorded."
    exps = {r["experiment_id"]: r for r in ledger.read("experiments")}
    cand = {}
    for eid, key in [("E001", "rule_cash0"), ("E002", "rule_cash0"),
                     ("E004a_logit", "strategy"), ("E004b_gbm", "strategy")]:
        cand[eid] = exps[eid]["results"]["holdout"][key]
    cand["buy_hold"] = exps["E001"]["results"]["holdout"]["buy_hold"]
    srs = np.array([c["sharpe_monthly"] for k, c in cand.items() if k != "buy_hold"])
    var_sr = float(srs.var(ddof=1))
    N = len(TRIALS)
    out = {}
    for k, c in cand.items():
        out[k] = {
            "sharpe_ann": c["sharpe_ann"],
            "psr_vs_0": stats.psr(c["sharpe_monthly"], c["months"], c["skew"], c["kurtosis_raw"]),
            "dsr": stats.dsr(c["sharpe_monthly"], c["months"], c["skew"], c["kurtosis_raw"], N, var_sr),
            # The bar that matters: does the strategy beat what you get for free?
            "psr_vs_buyhold_sr": stats.psr(c["sharpe_monthly"], c["months"], c["skew"], c["kurtosis_raw"],
                                           sr_star=cand["buy_hold"]["sharpe_monthly"]),
        }
    rec = {"n_trials": N, "trials": TRIALS, "var_monthly_sr_across_candidates": var_sr,
           "expected_max_sr_monthly_under_null": stats.expected_max_sr(N, var_sr), "results": out}
    ledger.append("audits", rec)
    txt = (f"# Multiple-testing audit (holdout 1990–2023)\n\nTrials counted: {N}. "
           "Note: the true number of trials is larger, because the published rules tested here were "
           "themselves selected from many variants by their authors, and the language model building "
           "this system already knows how these strategies performed historically.\n\n"
           "| strategy | Sharpe (ann.) | PSR vs 0 | Deflated SR | P(SR > buy-and-hold SR) |\n|---|---|---|---|---|\n")
    for k, r in out.items():
        txt += f"| {k} | {r['sharpe_ann']:.3f} | {r['psr_vs_0']:.3f} | {r['dsr']:.3f} | {r['psr_vs_buyhold_sr']:.3f} |\n"
    print(write_report("Z_multiple_testing", txt))
    print(txt)
