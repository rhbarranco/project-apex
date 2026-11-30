# E004 — Can standard ML predict next-month index direction from price/rate/valuation features?

**Written before running.**

**Target.** 1 if the total return of month t+2 (skip=1) is > 0, else 0.

**Features (PIT, end of month t).** mom1, mom3, mom6, mom12, sma10_gap, vol12, long_rate,
long_rate_chg12, log_cape_pit. No feature selection; this list is fixed.

**Models.** (a) L2 logistic regression (C=1.0, standardized features), (b) HistGradientBoosting
(max_depth=3, learning_rate=0.05, max_iter=200, early stopping off). No tuning.

**Protocol.** Walk-forward, expanding window, refit every 12 months, first prediction 1950-01
(training data 1881-1949 after feature warm-up; a 2-month gap between last training label and prediction
date so labels are never unknown at fit time).

**Benchmark.** Climatology: expanding base rate of up-months known at time t.

**Primary hypothesis.** Brier skill score vs climatology > 0 in validation (1950-1989) AND holdout
(1990-2023), with the paired block-bootstrap 95% CI excluding 0.

**Secondary.** A long/cash rule (long if p > 0.5) beats buy-and-hold on net Sharpe in the holdout.

**Holdout.** Evaluated once per model.
