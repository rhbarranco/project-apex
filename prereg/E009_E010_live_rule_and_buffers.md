# E009 / E010 — Validate the exact live rule; test whipsaw buffers

**Written before pulling the data.** Owner approved running the A-list fixes on 2026-11-30 ("do the rest").

**Data.** SPY daily closes (split-adjusted) and dividends from Bigdata.com, 1993-02 to 2026-11, via
bigdata_computer. Total return = price change plus dividends paid in the month. Cash = 0 (primary);
upper bound = prior month's 10-year Treasury yield / 12 (FRED mirror). Costs: 5 bps one-way per switch
(ETF era). The period overlaps the 1990–2023 holdout already used by E001; these are implementation
checks and a pre-specified rule choice, not new discoveries, and are counted as trials.

## E009 — does the live implementation behave like the tested rule?
Compare on identical SPY data:
- LIVE: decide at each month-end close (close vs 10-month average of month-end closes, including the
  current one); hold the chosen asset for the next calendar month.
- TESTED: E001 construction (monthly-average prices, 10-month average of monthly averages, one-month skip).
- Buy-and-hold SPY.
Report CAGR, vol, Sharpe, max drawdown, switches per year, and paired-bootstrap Sharpe differences.
**Pass criterion:** LIVE max drawdown smaller than buy-and-hold, and LIVE Sharpe not below TESTED by more
than 0.10. If it fails, the live log must say so and the rule is flagged for review before the next
month-end.

## E010 — do buffer bands reduce whipsaw without hurting results?
Variants of LIVE (state machine; start in stocks):
- B0: base (no band).
- B1: 1% band. Go to safe only if close < avg x 0.99; back to stocks only if close > avg x 1.01; else hold prior state.
- B2: 2% band, same logic with 0.98 / 1.02.
- H: half-step. 100% stocks above avg x 1.02, 0% below avg x 0.98, 50% in between.
**Decision rule (mechanical):** among B1, B2, H, keep those with (switches per year at least 30% lower
than B0) AND (net Sharpe at most 0.05 below B0). Adopt the one with the fewest switches; ties go to the
higher Sharpe. If none qualifies, keep B0. An adopted change takes effect at the NEXT month-end decision
(not the 2026-11-30 decision) and is logged in the Live Log's rule section.

## A7 — forecast baseline
Recompute the up-month base rate from SPY month-end closes (price), 1993-02 to 2026-10. If it differs
from 57.4% by more than 1 percentage point, update the Live Log baseline starting with the next
prediction (the 2026-11-30 prediction keeps whatever value the scheduled run logs).
