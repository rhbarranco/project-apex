# E011 — Weekly sector rotation (validation stage)

**Verdict:** NOT SUPPORTED. No signal survived validation after Holm correction. Holdout (2020–2026) not spent.

Net annualized excess return of the top-3 sectors vs the equal-weight nine (5 bps costs), Newey-West t:

| signal | train 2000–2012 | t | validation 2013–2019 | t |
|---|---|---|---|---|
| S1 12-1 momentum | +0.8% | +0.37 | −1.4% | −0.71 |
| S2 4-week momentum | −5.3% | −2.28 | −3.8% | −1.95 |
| S3 1-week reversal | +0.4% | +0.15 | −2.8% | −1.44 |
| S4 26-week momentum | −2.3% | −1.01 | −0.2% | −0.09 |
| S5 low volatility | −2.4% | −0.98 | +0.2% | +0.10 |
| S6 52-week high | −3.1% | −1.32 | +0.2% | +0.11 |

Observation (post-hoc, not a finding): S2 was significantly negative in both periods, suggesting a 4-week
sector *reversal*. It can only be tested on the untouched 2020–2026 data as a new pre-registered experiment (E012).
