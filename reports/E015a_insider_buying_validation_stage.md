# E015a: insider open-market purchases

Verdict: **NOT SUPPORTED (validation)**

Universe: 170 S&P 500 tickers (A to roughly E by company name; budget limit). Officer or director purchases of at least $25,000, by filing date, prior 3 months. Equal-weight, 3-month hold, minus equal-weight universe, net of 10 bps one-way.

| period | quarters | skipped | median names | mean excess/qtr | annualized | hit rate | NW t | p (one-sided) |
|---|---|---|---|---|---|---|---|---|
| train | 28 | 0 | 20 | 0.0059 | 0.024 | 0.54 | 1.53 | 0.063 |
| validation | 16 | 0 | 20 | -0.0002 | -0.001 | 0.56 | -0.02 | 0.509 |

Secondary (6-month hold, overlapping, NW lag 2; not used for the verdict):

| period | mean excess per 6m | NW t |
|---|---|---|
| train | 0.0004 | 0.08 |
| validation | 0.0113 | 0.76 |

Caveats: current-constituent universe (survivorship bias favors both legs); price returns only; partial universe reduces power.
