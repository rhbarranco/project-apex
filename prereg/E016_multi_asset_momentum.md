# E016 — Multi-asset momentum: what to own each month across stocks, bonds, gold, real estate

**Written before pulling any data for it.** Owner request 2026-12-02: a predictor of what and when
to invest in. Sector momentum was already tested weekly in E011 (failed validation), so this test
uses a different universe: whole asset classes, including defensive ones.

**Universe (8 ETFs).** SPY (US stocks), EFA (developed international stocks), EEM (emerging
markets), VNQ (US real estate), GLD (gold), DBC (commodities), IEF (7-10 year Treasuries), TLT
(20+ year Treasuries). Cash proxy: SHY (1-3 year Treasuries). Source: Bigdata.com daily closes
(split-adjusted) plus dividends, monthly total returns = (month-end close + dividends with ex-date
in the month) / prior month-end close - 1.

**Rule (fixed, no tuning; Antonacci-style dual momentum, Faber GTAA family).** At each month-end,
rank the 8 by trailing 12-month total return. Hold the top 3, equal weight, for the next month.
Any of the 3 whose 12-month return is below SHY's 12-month return is replaced by SHY.
Costs: 10 bps one-way per unit of turnover. Signal at month-end close, return over the next month
(close-to-close; real entry would be the next open, disclosed).

**Periods (by holding month).** First signal needs 12 months of returns for all ETFs (DBC starts
2006-02). Train: first available to 2013-12. Validation: 2014-01 to 2019-12. Holdout: 2020-01 to
2026-11. Caveat: SPY's 2020-2026 path was already seen in E009/E010; this multi-asset rule has not been.

**Pass rule.** Primary: the strategy's Sharpe ratio (monthly, excess of SHY) exceeds SPY
buy-and-hold's, stationary bootstrap one-sided p < 0.05 (apex.stats.bootstrap_sharpe_diff), in
validation; then the same test once in the holdout. Reported, not used for the verdict: CAGR, max
drawdown, versus SPY, a 60/40 SPY/IEF mix, and the equal-weight 8.

A pass leads to paper trading the monthly list in the Live Log, not straight to real money.
