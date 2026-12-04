# E018: earnings surprise drift (S&P 500, monthly)

Verdict: **NOT SUPPORTED (validation)**

Long top-quintile surprise, short bottom quintile among the month's reporters; hold one month; 40 bps monthly cost. Universe: today's S&P 500 (survivorship-biased).

| period | version | months | mean/month | annualized | hit rate | NW t | p |
|---|---|---|---|---|---|---|---|
| train | long_short | 90 | -0.0015 | -0.018 | 0.47 | -0.65 | 0.743 |
| train | long_only_vs_universe | 90 | -0.0015 | -0.017 | 0.48 | -0.77 | 0.780 |
| train | long_short_3m_hold | 90 | -0.0079 | -0.091 | 0.42 | -1.44 | 0.925 |
| validation | long_short | 56 | -0.0023 | -0.027 | 0.45 | -1.04 | 0.850 |
| validation | long_only_vs_universe | 56 | -0.0034 | -0.040 | 0.39 | -1.91 | 0.972 |
| validation | long_short_3m_hold | 56 | 0.0022 | 0.026 | 0.43 | 0.43 | 0.333 |

Median reporting firms per month: 112 (quarter-end months are thin).
