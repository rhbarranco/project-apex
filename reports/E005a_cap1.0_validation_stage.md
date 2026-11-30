# E005a_cap1.0 — volatility-managed exposure

**Verdict:** NOT SUPPORTED (failed at validation stage; holdout not used)

## train
| strategy | start | end | cagr | vol_ann | sharpe_ann | sortino_ann | max_drawdown |
|---|---|---|---|---|---|---|---|
| buy_hold | 1871-12-01 | 1949-12-01 | 0.072 | 0.158 | 0.518 | 0.519 | -0.818 |
| volmanaged_cash0 | 1871-12-01 | 1949-12-01 | 0.058 | 0.106 | 0.586 | 0.587 | -0.533 |
| volmanaged_cash_longrate | 1871-12-01 | 1949-12-01 | 0.066 | 0.106 | 0.657 | 0.657 | -0.504 |
| sma10_reference | 1871-12-01 | 1949-12-01 | 0.045 | 0.097 | 0.502 | 0.411 | -0.537 |

Average weight 0.79; turnover 0.79x/yr. Sharpe diff vs buy-hold +0.068 [-0.066, +0.190]; vs SMA10 +0.083 [-0.134, +0.271].

## validation
| strategy | start | end | cagr | vol_ann | sharpe_ann | sortino_ann | max_drawdown |
|---|---|---|---|---|---|---|---|
| buy_hold | 1950-01-01 | 1989-12-01 | 0.124 | 0.118 | 1.054 | 1.012 | -0.392 |
| volmanaged_cash0 | 1950-01-01 | 1989-12-01 | 0.096 | 0.102 | 0.955 | 0.892 | -0.318 |
| volmanaged_cash_longrate | 1950-01-01 | 1989-12-01 | 0.105 | 0.102 | 1.037 | 0.969 | -0.303 |
| sma10_reference | 1950-01-01 | 1989-12-01 | 0.086 | 0.091 | 0.961 | 0.882 | -0.267 |

Average weight 0.89; turnover 0.54x/yr. Sharpe diff vs buy-hold -0.099 [-0.184, -0.015]; vs SMA10 -0.006 [-0.222, +0.215].

