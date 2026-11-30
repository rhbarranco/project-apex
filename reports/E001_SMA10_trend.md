# E001 — SMA10 trend vs buy-and-hold (S&P composite, total return)

**Verdict:** MIXED (drawdown reduced; Sharpe advantage not significant)

## train
| strategy | start | end | cagr | vol_ann | sharpe_ann | sortino_ann | max_drawdown |
|---|---|---|---|---|---|---|---|
| buy_hold | 1871-12-01 | 1949-12-01 | 0.072 | 0.158 | 0.518 | 0.519 | -0.818 |
| rule_cash0 | 1871-12-01 | 1949-12-01 | 0.045 | 0.097 | 0.502 | 0.411 | -0.537 |
| rule_cash_longrate | 1871-12-01 | 1949-12-01 | 0.062 | 0.097 | 0.674 | 0.550 | -0.491 |

Time in market 55%; annual turnover 1.45x. Sharpe difference (rule, cash=0) minus buy-hold: -0.015, 95% block-bootstrap CI [-0.239, +0.222].

## validation
| strategy | start | end | cagr | vol_ann | sharpe_ann | sortino_ann | max_drawdown |
|---|---|---|---|---|---|---|---|
| buy_hold | 1950-01-01 | 1989-12-01 | 0.124 | 0.118 | 1.054 | 1.012 | -0.392 |
| rule_cash0 | 1950-01-01 | 1989-12-01 | 0.086 | 0.091 | 0.961 | 0.882 | -0.267 |
| rule_cash_longrate | 1950-01-01 | 1989-12-01 | 0.110 | 0.089 | 1.220 | 1.072 | -0.250 |

Time in market 69%; annual turnover 1.30x. Sharpe difference (rule, cash=0) minus buy-hold: -0.093, 95% block-bootstrap CI [-0.318, +0.135].

## holdout
| strategy | start | end | cagr | vol_ann | sharpe_ann | sortino_ann | max_drawdown |
|---|---|---|---|---|---|---|---|
| buy_hold | 1990-01-01 | 2023-06-01 | 0.100 | 0.124 | 0.838 | 0.701 | -0.490 |
| rule_cash0 | 1990-01-01 | 2023-06-01 | 0.084 | 0.089 | 0.952 | 0.802 | -0.189 |
| rule_cash_longrate | 1990-01-01 | 2023-06-01 | 0.096 | 0.089 | 1.083 | 0.820 | -0.189 |

Time in market 74%; annual turnover 1.25x. Sharpe difference (rule, cash=0) minus buy-hold: +0.114, 95% block-bootstrap CI [-0.306, +0.566].

## post_publication
| strategy | start | end | cagr | vol_ann | sharpe_ann | sortino_ann | max_drawdown |
|---|---|---|---|---|---|---|---|
| buy_hold | 2007-01-01 | 2023-06-01 | 0.092 | 0.134 | 0.725 | 0.552 | -0.490 |
| rule_cash0 | 2007-01-01 | 2023-06-01 | 0.083 | 0.097 | 0.872 | 0.628 | -0.189 |
| rule_cash_longrate | 2007-01-01 | 2023-06-01 | 0.091 | 0.096 | 0.953 | 0.627 | -0.189 |

Time in market 74%; annual turnover 0.97x. Sharpe difference (rule, cash=0) minus buy-hold: +0.147, 95% block-bootstrap CI [-0.454, +0.819].

