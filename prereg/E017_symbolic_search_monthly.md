# E017 — Bounded symbolic search for next-month S&P 500 excess returns (monthly, 1881–1989)

**Written and committed before the search runs.** Owner approved Phase II on 2026-12-03 ("go").
First use of the independent package's grammar inside Apex (`apex/discovery`, upstream hashes in
`apex/discovery/__init__.py`). Branch `phase2`. Holdout (1990+) is not touched.

**Why this target.** The equity-premium prediction literature (Goyal & Welch 2008; Campbell &
Thompson 2008) finds that single valuation and rate predictors rarely beat the historical mean
out of sample. Apex E006/E008 agree. A bounded nonlinear search over the same point-in-time inputs
asks whether simple interactions or thresholds do better, with an explicit full-search null.
The package's daily-factor result (1980s, French data) is NOT used to choose anything here.

**Data.** `shiller.build_panel()` (data_manifest sha 37295fed…). Inputs: the 13 `f_*` point-in-time
features (mom1, mom3, mom6, mom12, sma10_gap, vol12, long_rate, long_rate_chg12, cape_pit,
log_cape_pit, earn_yield_pit, div_yield_pit, infl12_pit) at month t.
Target: excess return in month t+2 (`ret_total - cash_longrate`), i.e. Apex's one-month execution
skip for monthly-average prices (E000). label_end = last day of month t+2.
Rows: decisions 1881-01 to 1989-10 (so every label ends by 1989-12). Missing inputs: training-median
imputation inside each fold (upstream `Scale`).

**Search (fixed).** `generate(13, budget=4096, seed=20261203)`; `search(...)` with complexity
penalty 1e-4 per node, batch 64. Expanding-window folds by decision date with purging
(`purged_fold`, gap_rows=2): validation windows 1950–59, 1960–69, 1970–79, 1980–89.
Objective: mean over folds of (fold MSE / fold training-mean MSE) + penalty x nodes.

**Baselines (per fold, reported).** Training mean (relative MSE 1 by construction); ridge
(alpha 1) on all 13 inputs; OLS on dividend yield alone (the classic single predictor).

**Full-search null (multiplicity).** Repeat the ENTIRE search B = 199 times with the target
circularly shifted against the inputs by a random offset of at least 120 months (seeded,
rng seed 17), preserving each series' own autocorrelation and breaking alignment. Null statistic:
the best objective found by each repeated search. p = (1 + #{null best <= observed best}) / (B + 1).

**Promotion rule (all required).** (1) search-adjusted p < 0.05; (2) the winner's mean relative
MSE < 1 (beats the mean) and below ridge's and dividend-yield OLS's mean relative MSE;
(3) relative MSE < 1 in at least 3 of 4 folds. Passing makes the formula a candidate for ONE
pre-registered holdout test (1990+) that requires the owner's explicit approval, then forward paper
forecasts. Failing ends the family: no reruns with other seeds, budgets or penalties without a new
pre-registration that counts this one.

**Accounting.** 4,096 candidate formulas in one family (correlated, not 4,096 independent trials);
199 x 4,096 null fits are calibration, not trials. Every candidate's fold scores are saved
(`results/E017/candidate_ledger.jsonl`, hash in the experiment record).

**Execution.** Through the durable queue (`apex/queue.py`), checkpointing after the real search and
after each block of 20 null replicates. Resource use is measured and reported.
