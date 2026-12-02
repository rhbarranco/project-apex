# E011 — Weekly sector rotation: can price patterns pick next week's best sectors?

**Written before pulling data.** Owner request 2026-12-02: a weekly signal for what to invest in.

**Universe.** Nine SPDR sector ETFs with full history since Dec 1998: XLB, XLE, XLF, XLI, XLK, XLP,
XLU, XLV, XLY (XLRE and XLC excluded: too short). Benchmarks: equal-weight of all nine (rebalanced
weekly) and SPY. Data: Bigdata.com daily closes (split-adjusted) plus dividends, computed in the
Bigdata.com sandbox; weekly = last close of each calendar week.

**Timing.** Rank at week t's close; hold the next week (week t+1 close-to-close total return).
Real-world entry would be the next open; this close-to-close approximation is disclosed, and a
one-week-skip robustness check is reported for any survivor.

**Costs.** 5 bps one-way per unit of turnover.

**Signals (fixed list, no tuning).**
- S1 MOM52_4: return over weeks t-52..t-4 (skip the last 4 weeks). Industry momentum (Moskowitz & Grinblatt 1999).
- S2 MOM4: return over the last 4 weeks.
- S3 REV1: minus last week's return (short-term reversal).
- S4 MOM26: return over the last 26 weeks.
- S5 LOWVOL: minus the std of weekly returns over the last 26 weeks.
- S6 HIGH52: price / 52-week high close (George & Hwang 2004).

**Strategy per signal.** Hold the top 3 ranked sectors, equal weight, rebalanced weekly.
Measure: weekly excess return of top-3 over the equal-weight nine, net of costs.

**Periods.** Train 2000-01 to 2012-12 (exploration only); validation 2013-01 to 2019-12; holdout
2020-01 to 2026-11 (once, owner approval required).

**Pass rule.** A signal survives validation if its annualized information ratio (mean/std of weekly
net excess x sqrt(52)) is > 0 with Newey-West (lag 4) one-sided p < 0.05 after Holm correction across
all six signals. Survivors go to the holdout with the same test. Nothing is used live unless it
passes the holdout AND then beats the equal-weight benchmark in at least 6 months of logged forward
paper trading.
