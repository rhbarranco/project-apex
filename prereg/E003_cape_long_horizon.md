# E003 — Does point-in-time CAPE forecast 10-year real returns out of sample?

**Written before running.**

**Model.** At each month t, regress annualized 10-year forward real total return on log CAPE, using only
pairs whose 10-year outcome was fully realized by month t (expanding window, minimum 30 years of
pairs). Forecast for t. Benchmark: expanding historical mean of realized 10-year returns over the same pairs.

**CAPE construction.** Our own PIT CAPE (earnings lagged 15 months pre-1926, 6 months after;
CPI lagged), not Shiller's published PE10, which uses contemporaneous earnings.

**Primary hypothesis.** Out-of-sample R^2 (Campbell-Thompson) > 0 over forecast origins
1950-01 to 1989-12 (validation) AND over 1990-01 to 2013-05 (holdout; last origin with a complete outcome
before the data end in 2023-06).

**Significance.** Clark-West test with Newey-West lags = 120 (overlapping outcomes). Effective sample is
roughly one independent observation per decade, so significance is expected to be weak even if R^2 > 0.
Report this explicitly.

**Holdout.** Evaluated once.
