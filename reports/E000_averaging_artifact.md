# E000 — Monthly-average artifact

**Verdict:** SUPPORTED: averaging artifact confirmed; adopt skip=1 for averaged-price data

## Synthetic random walk (no true predictability), SMA10, no costs
| execution | mean annualized Sharpe | 5th pct | 95th pct |
|---|---|---|---|
| skip=0 (naive) | 0.311 | 0.152 | 0.484 |
| skip=1 (clean) | -0.000 | -0.189 | 0.189 |

## Real S&P composite, train period 1871-1949, SMA10, net of costs, cash = 0
| execution | CAGR | Sharpe | MaxDD |
|---|---|---|---|
| skip=0 | 6.424% | 0.665 | -48.8% |
| skip=1 | 4.502% | 0.502 | -53.7% |

Interpretation: any trend-following result computed on monthly-average prices without a skip month
is contaminated. Many popular long-history backtests use exactly this data naively.
