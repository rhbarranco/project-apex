# E005b_cap1.5 — volatility-managed exposure

**Verdict:** NOT SUPPORTED (failed at validation stage; holdout not used)

## train
| strategy | start | end | cagr | vol_ann | sharpe_ann | sortino_ann | max_drawdown |
|---|---|---|---|---|---|---|---|
| buy_hold | 1871-12-01 | 1949-12-01 | 0.072 | 0.158 | 0.518 | 0.519 | -0.818 |
| volmanaged_cash0 | 1871-12-01 | 1949-12-01 | 0.053 | 0.118 | 0.499 | 0.494 | -0.533 |
| volmanaged_cash_longrate | 1871-12-01 | 1949-12-01 | 0.061 | 0.118 | 0.562 | 0.555 | -0.504 |
| sma10_reference | 1871-12-01 | 1949-12-01 | 0.045 | 0.097 | 0.502 | 0.411 | -0.537 |

Average weight 0.88; turnover 1.42x/yr. Sharpe diff vs buy-hold -0.019 [-0.189, +0.123]; vs SMA10 -0.003 [-0.230, +0.192].

## validation
| strategy | start | end | cagr | vol_ann | sharpe_ann | sortino_ann | max_drawdown |
|---|---|---|---|---|---|---|---|
| buy_hold | 1950-01-01 | 1989-12-01 | 0.124 | 0.118 | 1.054 | 1.012 | -0.392 |
| volmanaged_cash0 | 1950-01-01 | 1989-12-01 | 0.102 | 0.120 | 0.877 | 0.852 | -0.351 |
| volmanaged_cash_longrate | 1950-01-01 | 1989-12-01 | 0.111 | 0.120 | 0.947 | 0.918 | -0.336 |
| sma10_reference | 1950-01-01 | 1989-12-01 | 0.086 | 0.091 | 0.961 | 0.882 | -0.267 |

Average weight 1.06; turnover 1.32x/yr. Sharpe diff vs buy-hold -0.177 [-0.313, -0.057]; vs SMA10 -0.084 [-0.304, +0.140].

