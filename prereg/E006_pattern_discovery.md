# E006 — Pattern discovery engine v1 (mass hypothesis testing with false-discovery control)

**Written before running.** Goal: search a broad space of historical patterns instead of testing one
idea at a time, while controlling the false discoveries that broad searches produce.

**Candidate signals (PIT, end of month t).** Defined in `apex/patterns.py`, fixed before running:
- Momentum / reversal: price change over 1, 2, 3, 6, 9, 12, 18, 24, 36, 60 months.
- Trend: gap to 3, 6, 10, 12, 24-month moving average.
- Volatility: std of monthly returns over 3, 6, 12, 24 months; ratio vol6/vol24.
- Drawdown from 12, 24, 60-month high.
- Extreme last month: indicator of change < -5%; indicator of change > +5%.
- Streak: consecutive up months (signed: negative for down streaks).
- Rates: long-rate level, 3- and 12-month change, real long rate (long rate minus PIT 12m inflation).
- Inflation: PIT 12-month CPI inflation; its 12-month change.
- Valuation: log CAPE (PIT), CAPE z-score (expanding), earnings yield, earnings yield minus long rate,
  dividend yield (PIT).
- Interactions: 12m momentum x high-volatility state; SMA10 gap x high-CAPE state.
- Calendar (one-month horizon only; the calendar is known in advance): target-month dummies
  (Jan–Dec), presidential-cycle year dummies (election, post-election, midterm, pre-election),
  Nov–Apr ("Halloween") indicator.

**Targets.** h=1: total return of month t+2 (skip=1). h=12: total return over months t+2..t+13.
Calendar signals tested at h=1 only.

**Test.** OLS slope of target on signal; HAC (Newey-West) t-stat, lags 3 for h=1, 18 for h=12.

**Discovery protocol.**
1. Train (1871–1949): Benjamini-Hochberg FDR at q = 0.10 across ALL tests. Also report how many
   tests pass a naive p < 0.05, to show the size of the false-discovery problem.
2. Validation (1950–1989): only train survivors; must have the SAME sign and one-sided p < 0.05 after
   Holm correction across survivors.
3. Holdout (1990–2023-06): only validation survivors, same rule; once, with the owner's approval.

A pattern is called "replicated" only after passing step 3. Every candidate and result is recorded.
