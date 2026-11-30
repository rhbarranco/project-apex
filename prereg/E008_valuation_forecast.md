# E008 — Is valuation a usable 12-month forecast, and does acting on it help an index investor?

**Written before running.** Follows E006, where log CAPE and dividend yield replicated as in-era
relationships with next-12-month returns in all three periods. This tests whether they work as
genuine out-of-sample forecasts and as an allocation rule.

**Target.** Total return over months t+2..t+13 (skip=1).

**Forecasts (expanding window, PIT).** At each month t, fit OLS on pairs whose outcome was fully
known by t (s <= t-14), minimum 240 pairs:
- M1: target on log CAPE (PIT).
- M2: target on dividend yield (PIT).
- MC: equal-weight average of M1 and M2 forecasts (forecast combination).
Benchmark: expanding historical mean of the target over the same pairs.

**Allocation rule (fixed, no tuning).** Equity weight = 1.0 when the MC forecast >= the benchmark
mean; 0.5 when below. Remainder in cash. Monthly rebalancing, era cost schedule, total returns.

**Hypotheses.**
- H1 (forecast skill): MC out-of-sample R² > 0 with Clark-West one-sided p < 0.05 (HAC lags 18)
  in validation (1950–1989) AND holdout (1990-01 to 2022-05, last origin with a complete outcome).
- H2 (usefulness): the allocation rule's net Sharpe exceeds buy-and-hold in the holdout with the
  paired block-bootstrap 95% CI excluding 0 (cash = 0 primary).
M1 and M2 are reported for transparency; verdicts are on MC only.

**Known risks, stated in advance.** Persistent predictors inflate in-sample significance (Stambaugh
bias); E003 found CAPE failing out of sample at 10 years after 1990; valuations stayed historically
high for most of 1990–2023, which would keep the rule at 50% equity for long stretches.

**Holdout.** Once. Owner approved running E008 end to end on 2026-11-30 ("run the next whatever you need to do").
