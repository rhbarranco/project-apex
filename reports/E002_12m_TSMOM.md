# E002 — 12m TSMOM vs buy-and-hold (S&P composite, total return)

**Verdict:** MIXED (drawdown reduced; Sharpe advantage not significant)

## train
| strategy | start | end | cagr | vol_ann | sharpe_ann | sortino_ann | max_drawdown |
|---|---|---|---|---|---|---|---|
| buy_hold | 1872-03-01 | 1949-12-01 | 0.071 | 0.158 | 0.513 | 0.515 | -0.818 |
| rule_cash0 | 1872-03-01 | 1949-12-01 | 0.044 | 0.098 | 0.486 | 0.371 | -0.485 |
| rule_cash_longrate | 1872-03-01 | 1949-12-01 | 0.061 | 0.097 | 0.662 | 0.503 | -0.450 |

Time in market 54%; annual turnover 0.95x. Sharpe difference (rule, cash=0) minus buy-hold: -0.027, 95% block-bootstrap CI [-0.265, +0.216].

## validation
| strategy | start | end | cagr | vol_ann | sharpe_ann | sortino_ann | max_drawdown |
|---|---|---|---|---|---|---|---|
| buy_hold | 1950-01-01 | 1989-12-01 | 0.124 | 0.118 | 1.054 | 1.012 | -0.392 |
| rule_cash0 | 1950-01-01 | 1989-12-01 | 0.074 | 0.095 | 0.796 | 0.683 | -0.262 |
| rule_cash_longrate | 1950-01-01 | 1989-12-01 | 0.096 | 0.094 | 1.025 | 0.857 | -0.260 |

Time in market 70%; annual turnover 0.88x. Sharpe difference (rule, cash=0) minus buy-hold: -0.257, 95% block-bootstrap CI [-0.489, -0.008].

## holdout
| strategy | start | end | cagr | vol_ann | sharpe_ann | sortino_ann | max_drawdown |
|---|---|---|---|---|---|---|---|
| buy_hold | 1990-01-01 | 2023-06-01 | 0.100 | 0.124 | 0.838 | 0.701 | -0.490 |
| rule_cash0 | 1990-01-01 | 2023-06-01 | 0.089 | 0.093 | 0.965 | 0.768 | -0.189 |
| rule_cash_longrate | 1990-01-01 | 2023-06-01 | 0.099 | 0.093 | 1.069 | 0.808 | -0.189 |

Time in market 78%; annual turnover 0.51x. Sharpe difference (rule, cash=0) minus buy-hold: +0.128, 95% block-bootstrap CI [-0.241, +0.519].

## post_publication
| strategy | start | end | cagr | vol_ann | sharpe_ann | sortino_ann | max_drawdown |
|---|---|---|---|---|---|---|---|
| buy_hold | 2012-01-01 | 2023-06-01 | 0.136 | 0.113 | 1.195 | 0.928 | -0.193 |
| rule_cash0 | 2012-01-01 | 2023-06-01 | 0.089 | 0.101 | 0.894 | 0.657 | -0.189 |
| rule_cash_longrate | 2012-01-01 | 2023-06-01 | 0.094 | 0.101 | 0.943 | 0.645 | -0.189 |

Time in market 83%; annual turnover 0.78x. Sharpe difference (rule, cash=0) minus buy-hold: -0.301, 95% block-bootstrap CI [-0.549, -0.025].

