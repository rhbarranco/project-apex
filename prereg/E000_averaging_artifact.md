# E000 — Monthly-average price artifact (data audit)

**Written before running.** Purpose: decide the execution-lag convention for every later experiment.

**Hypothesis.** Because Shiller prices are monthly averages of daily closes, a trend signal formed
on month t's average and earning month t+1's average-to-average return will show positive
performance even when the underlying daily prices are a pure random walk.

**Test.**
1. Synthetic: 500 simulated paths of 21-day/month Gaussian random walks (no predictability, zero drift
   to remove drift effects), averaged to months. Run the 10-month SMA rule with skip=0 and skip=1.
   Record the mean and distribution of annualized Sharpe of (strategy minus 0.5 x asset), i.e. timing alpha.
2. Real data, TRAIN period only (1871-1949): same rule, skip=0 vs skip=1.

**Decision rule.** If synthetic skip=0 mean timing Sharpe is materially above 0 (> 0.1) and skip=1 is
near 0 (|x| < 0.05), adopt skip=1 as the default for all averaged-price data.

**Holdout.** Not used.
