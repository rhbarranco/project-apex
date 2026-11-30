# E008 — Valuation as a 12-month forecast and allocation rule

**Verdict:** H1 forecast skill: NOT SUPPORTED; H2 allocation beats buy-and-hold: NOT SUPPORTED

## Forecast skill (out-of-sample R² vs historical mean)
| window | model | OOS R² | Clark-West p |
|---|---|---|---|
| validation (1950-01–1989-12) | M1_cape | +0.117 | 0.001 |
| validation (1950-01–1989-12) | M2_divyield | +0.015 | 0.060 |
| validation (1950-01–1989-12) | MC | +0.092 | 0.002 |
| holdout (1990-01–2022-05) | M1_cape | -0.236 | 0.426 |
| holdout (1990-01–2022-05) | M2_divyield | -0.148 | 0.530 |
| holdout (1990-01–2022-05) | MC | -0.183 | 0.467 |

## Allocation rule, validation
| strategy | start | end | cagr | vol_ann | sharpe_ann | sortino_ann | max_drawdown |
|---|---|---|---|---|---|---|---|
| buy_hold | 1950-01-01 | 1989-12-01 | 0.124 | 0.118 | 1.054 | 1.012 | -0.392 |
| valuation_rule_cash0 | 1950-01-01 | 1989-12-01 | 0.092 | 0.089 | 1.037 | 1.071 | -0.276 |
| valuation_rule_cash_longrate | 1950-01-01 | 1989-12-01 | 0.110 | 0.089 | 1.227 | 1.226 | -0.236 |
| sma10_reference | 1950-01-01 | 1989-12-01 | 0.086 | 0.091 | 0.961 | 0.882 | -0.267 |

Months at 50% equity: 60%. Sharpe diff vs buy-hold -0.017 [-0.143, +0.100].

## Allocation rule, holdout
| strategy | start | end | cagr | vol_ann | sharpe_ann | sortino_ann | max_drawdown |
|---|---|---|---|---|---|---|---|
| buy_hold | 1990-01-01 | 2023-06-01 | 0.100 | 0.124 | 0.838 | 0.701 | -0.490 |
| valuation_rule_cash0 | 1990-01-01 | 2023-06-01 | 0.052 | 0.063 | 0.844 | 0.714 | -0.278 |
| valuation_rule_cash_longrate | 1990-01-01 | 2023-06-01 | 0.075 | 0.063 | 1.184 | 0.964 | -0.259 |
| sma10_reference | 1990-01-01 | 2023-06-01 | 0.084 | 0.089 | 0.952 | 0.802 | -0.189 |

Months at 50% equity: 100%. Sharpe diff vs buy-hold +0.006 [-0.001, +0.024].
