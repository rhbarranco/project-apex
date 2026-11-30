# E005 — Volatility-managed equity exposure

**Written before running.** Motivation: volatility clusters and is forecastable; expected returns do not
rise proportionally with volatility, so cutting exposure when volatility is high may improve
risk-adjusted returns (Moreira & Muir, "Volatility-Managed Portfolios", J. Finance 2017, used daily data
on factors; this is an index-level, monthly-data analogue).

**Rule.** At end of month t:
- sigma_t = standard deviation of the last 6 monthly total returns (PIT).
- target_t = median of all sigma values up to and including t (expanding, PIT).
- weight_t = min(cap, target_t / sigma_t).

**Variants (fixed, not tuned).**
- E005a: cap = 1.0 (no leverage). Primary.
- E005b: cap = 1.5; borrowed portion costs the cash proxy plus 100 bps/yr.

**Settings.** skip = 1; era cost schedule; total returns; cash = 0 (primary) and long-rate bound.

**Primary hypothesis (each variant).** Net Sharpe exceeds buy-and-hold with the paired block-bootstrap
95% CI excluding 0, in validation (1950–1989) AND holdout (1990–2023-06).

**Secondary.** Max drawdown smaller than buy-and-hold; Sharpe vs the E001 SMA10 rule reported.

**Holdout.** Once per variant, only with the owner's approval.
