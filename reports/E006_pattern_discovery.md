# E006 — Pattern discovery engine v1

**Verdict:** 2 pattern(s) replicated through holdout

Tests run on 1871–1949: **95**. Passing a naive p < 0.05: **15** (about 5 would pass by pure chance). Surviving false-discovery control (BH q=0.10): **9**. Replicating in 1950–1989 (same sign, Holm-corrected): **5**.

## Train survivors and their validation result
| signal | horizon | train t | validation t | validation p (same sign) | replicated |
|---|---|---|---|---|---|
| cal_month_01 | 1m | +4.46 | +2.18 | 0.0145 | no |
| earn_yield_minus_long_rate | 12m | +3.61 | +2.19 | 0.0141 | no |
| long_rate_chg12 | 1m | -3.55 | -2.84 | 0.0023 | YES |
| long_rate_chg3 | 12m | -3.26 | -2.48 | 0.0066 | YES |
| mom60 | 12m | -3.12 | -0.37 | 0.3566 | no |
| long_rate_chg3 | 1m | -3.07 | -1.30 | 0.0971 | no |
| earn_yield | 12m | +2.84 | +3.95 | 0.0000 | YES |
| log_cape | 12m | -2.80 | -3.79 | 0.0001 | YES |
| div_yield | 12m | +2.60 | +3.59 | 0.0002 | YES |

## Ten strongest train results that did NOT survive FDR (the near misses)
| signal | horizon | train t | p |
|---|---|---|---|
| earn_yield_minus_long_rate | 1m | +2.53 | 0.0113 |
| log_cape | 1m | -2.28 | 0.0227 |
| cape_z | 12m | -2.22 | 0.0262 |
| earn_yield | 1m | +2.16 | 0.0305 |
| cape_z | 1m | -2.05 | 0.0406 |
| cal_month_07 | 1m | +1.97 | 0.0492 |
| mom60 | 1m | -1.81 | 0.0707 |
| vol6_over_vol24 | 1m | -1.78 | 0.0743 |
| drawdown60 | 12m | -1.78 | 0.0754 |
| long_rate_chg12 | 12m | -1.70 | 0.0890 |

## Holdout
| signal | horizon | t | p (same sign) |
|---|---|---|---|
| long_rate_chg3 | 12m | -0.10 | 0.4618 |
| long_rate_chg12 | 1m | -0.16 | 0.4372 |
| log_cape | 12m | -2.67 | 0.0038 |
| earn_yield | 12m | +1.28 | 0.0998 |
| div_yield | 12m | +2.82 | 0.0024 |
