# E016: multi-asset dual momentum

Verdict: **NOT SUPPORTED (validation)**

Each month: hold the top 3 of SPY, EFA, EEM, VNQ, GLD, DBC, IEF, TLT by 12-month total return; any of the 3 trailing short-term Treasuries (SHY) is replaced by SHY. 10 bps costs.

## train (2007-03 to 2013-12, 82 months)

| portfolio | CAGR | volatility | Sharpe | max drawdown |
|---|---|---|---|---|
| strategy | 0.063 | 0.142 | 0.32 | -0.234 |
| SPY | 0.063 | 0.170 | 0.29 | -0.508 |
| sixty_forty | 0.066 | 0.098 | 0.43 | -0.295 |
| eq8 | 0.056 | 0.134 | 0.28 | -0.345 |

Sharpe difference vs SPY: 0.03 (95% CI -0.81 to 0.81; one-sided p 0.478). Avg monthly turnover 0.30.

## validation (2014-01 to 2019-12, 72 months)

| portfolio | CAGR | volatility | Sharpe | max drawdown |
|---|---|---|---|---|
| strategy | 0.033 | 0.098 | 0.27 | -0.200 |
| SPY | 0.119 | 0.114 | 0.92 | -0.135 |
| sixty_forty | 0.088 | 0.064 | 1.16 | -0.069 |
| eq8 | 0.051 | 0.071 | 0.60 | -0.117 |

Sharpe difference vs SPY: -0.66 (95% CI -1.26 to -0.12; one-sided p 0.991). Avg monthly turnover 0.35.

