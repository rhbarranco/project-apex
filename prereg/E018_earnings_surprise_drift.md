# E018 — Earnings surprise drift (PEAD), S&P 500 stocks, monthly, 2001–2026

**Written and committed before any price data for this test is pulled.** Owner request 2026-12-03
("run your next thing"). Branch `phase2`. A new information source for Apex: company earnings
versus analyst forecasts. Literature: Ball & Brown (1968), Bernard & Thomas (1989), Livnat &
Mendenhall (2006); the drift is documented but reported to have shrunk in large caps after 2000
(e.g. Martineau 2022), so a failure here would not be surprising.

**Data checked before writing (no returns looked at).** Bigdata.com `earnings_history`: about 93% of
reports since 2000 carry both actual and estimated EPS (150-firm sample). Caveats: unknown whether
`eps_estimated` is the consensus as of the announcement or a later revision; reported EPS may be
adjusted; reporting_date has no time of day.

**Universe.** The 499 entities in SPY today (`etf_holdings`). Survivorship bias: firms that left the
index are missing. The primary test is long-short within the same universe, which limits but does
not remove the bias. Prices: Bigdata.com split-adjusted month-end closes, price only.

**Signal (fixed).** For month t, events are reports with reporting_date in month t and strictly
before the month's last trading day (so the announcement is in the month-end close even if it came
after a close), with actual and estimated EPS present and prior month-end price >= $5.
Surprise = (eps_actual - eps_estimated) / close at month-end t-1. If a firm reports twice in a
month, the later report is used.

**Portfolios.** At month-end t, rank that month's reporters by surprise. Long the top quintile,
short the bottom quintile, equal weight, held for month t+1 (close to close). Skip the month if
either leg has fewer than 10 stocks. Costs: 10 bps one-way on each leg, assuming full turnover
(40 bps per month for the long-short). Secondary (reported, not for the verdict): top quintile
minus the equal-weight universe (a long-only version), and a 3-month hold (overlapping, NW lag 3).

**Periods (by holding month).** Train 2001-01 to 2012-12; validation 2013-01 to 2019-12; holdout
2020-01 to 2026-11 (one use, owner approval).

**Pass rule.** Validation: mean net long-short return > 0 and Newey-West (lag 3) one-sided p < 0.05.
Then the same test once in the holdout. Added to the multiple-testing trial list as one trial.
