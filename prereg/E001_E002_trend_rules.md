# E001 / E002 — Published trend rules on the S&P composite, 1871-2023

**Written before running.** Parameters are taken from the published literature, not fit here.

| ID | Rule | Source of parameter | Publication cutoff for "post-publication" test |
|---|---|---|---|
| E001 | Hold equities if price > 10-month SMA, else cash | Faber (2007) | 2007-01 onward |
| E002 | Hold equities if trailing 12-month price change > 0, else cash | Moskowitz, Ooi & Pedersen (2012) TSMOM | 2012-01 onward |

Note: both papers studied data overlapping our validation and holdout windows. The holdout is
therefore **not** a clean test of the published rule; the post-publication window is the cleanest
available out-of-sample test. This is publication bias that cannot be removed, only disclosed.

**Primary hypothesis (each rule).** Net-of-cost annualized Sharpe ratio exceeds buy-and-hold over the
holdout (1990-01 to 2023-06), with the paired stationary-bootstrap 95% CI for the difference excluding 0.

**Secondary.** Maximum drawdown is smaller in magnitude than buy-and-hold.

**Settings.** skip=1 (from E000), era cost schedule from config, total returns incl. dividends.
Cash: report both bounds (0% and prior-month long rate / 12). Sharpe is computed on raw returns
(rf=0) for strategy and benchmark alike. The primary verdict uses cash = 0%, the conservative case
for a rule that sits in cash part of the time.

**Verdict categories.** SUPPORTED (primary passes) / NOT SUPPORTED / MIXED (secondary only).

**Holdout.** Evaluated once per rule, via ledger.holdout_guard.
