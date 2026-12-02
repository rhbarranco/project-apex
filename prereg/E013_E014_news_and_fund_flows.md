# E013 / E014 — Information-based signals: news sentiment and institutional fund flows

**Written before pulling any signal or return data** (only data-availability probes were run: company
sentiment back to 2005, 13F trends back to 2013, search-volume sentiment available by date).
Owner approval for the full pipeline including the one-time holdout: "test all thoroughly" (2026-12-02).

## E013 — Does sector news sentiment predict next week's best sectors?
Universe and evaluation identical to E011 (9 SPDR sector ETFs, top 3 equal weight, weekly, 5 bps,
net excess vs equal-weight nine, Newey-West lag 4).
**Sentiment data:** Bigdata.com `search.volume` (daily document count and average sentiment of news
matching a query, by publication date, so point-in-time). One fixed query per sector:
XLB "materials sector stocks", XLE "energy sector stocks", XLF "financial sector stocks",
XLI "industrial sector stocks", XLK "technology sector stocks", XLP "consumer staples stocks",
XLU "utilities sector stocks", XLV "healthcare sector stocks", XLY "consumer discretionary stocks".
Weekly = average over the calendar week ending Friday.
**Signals:**
- N1 TONE: 4-week average sentiment, z-scored against that sector's own trailing 52 weeks.
- N2 TONE_CHANGE: 4-week average sentiment minus 13-week average sentiment.
- N3 ATTENTION: 4-week document count / trailing 52-week average (abnormal attention). Two-sided test.
**Periods:** train 2006–2014, validation 2015–2019, holdout 2020-01 to 2026-11.
**Pass:** Holm across N1–N3 at validation (one-sided for N1, N2; two-sided for N3, direction taken from
train); survivors tested once on holdout with the same rule.

## E014 — Do stocks that institutions are piling into outperform?
**Universe:** current SPY holdings (about 500 large US stocks). SURVIVORSHIP-BIASED: today's members are
used for all history, so delisted and dropped companies are missing. Results are exploratory and can
only reject, not establish, a live signal.
**Signal:** quarterly `holders_change_percent` from 13F trends (percent change in the number of funds
holding the stock). 13F filings are due 45 days after quarter end, so the signal for quarter q is used
at the end of the second month after the quarter (end of Feb, May, Aug, Nov).
**Strategy:** at each formation date, rank stocks; compare top quintile vs bottom quintile and top
quintile vs the equal-weight universe over the next 3 months (price returns, split-adjusted; dividends
excluded and disclosed). Costs 10 bps one-way.
**Periods:** train formations 2014–2018, validation 2019–2021, holdout 2022 to latest complete.
**Pass:** top-minus-equal-weight mean > 0 with one-sided p < 0.05 (Newey-West lag 1 on quarterly
series) in validation, then in holdout. Because of survivorship bias, a pass leads only to a clean
re-test with point-in-time membership before any live use.

## E015 — Insider and congressional buying (blocked)
Requires Financial Datasets credits (account balance $0). Not run until the owner approves spending.
