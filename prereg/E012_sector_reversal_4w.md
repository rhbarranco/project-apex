# E012 — 4-week sector reversal (hypothesis formed from E011 train + validation)

**Written before any test on 2020–2026.** In E011, buying the top-3 sectors by 4-week momentum
underperformed the equal-weight nine in both 2000–2012 (t −2.28) and 2013–2019 (t −1.95). That suggests
the opposite: last month's worst sectors outperform next week.

**Rule.** Each week, rank the nine SPDR sector ETFs by 4-week total return; hold the BOTTOM 3, equal weight,
next week. Cost 5 bps one-way per turnover. Same data and construction as E011.

**Test.** Only on the untouched holdout, 2020-01 to 2026-11, run once. Pass: annualized net excess vs
equal-weight > 0 with Newey-West (lag 4) one-sided p < 0.05. Also report a one-week-skip version
(rank at week t, hold week t+2) as a robustness check; a pass that disappears with the skip is flagged fragile.

**Use.** Even if it passes, it goes live only after at least 6 months of logged forward paper trading
beating the equal-weight benchmark net of costs.
