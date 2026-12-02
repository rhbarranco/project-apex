# E015 — Insider buying and congressional buying

**Written before downloading the data.** Owner funded $20 of Financial Datasets credits on 2026-12-02 and
approved the full test, including the one-time holdout ("test all thoroughly").

**Universe.** Current S&P 500 constituents (survivorship-biased; same caveat as E014). Prices: Bigdata.com
split-adjusted closes at quarterly formation dates (end of Feb, May, Aug, Nov). Price returns only.
Costs 10 bps one-way.

**Point in time.** Every signal uses the FILING date (when the public could see it), never the
transaction date.

## E015a — Insider open-market purchases
Signal stock = at least one open-market PURCHASE of the company's common stock by an officer or
director, worth at least $25,000, filed in the 3 months before the formation date.
Portfolio = equal-weight signal stocks (require at least 10 in a quarter; otherwise the quarter is
skipped), held 3 months. Measure: return minus the equal-weight universe, net of costs.
Secondary (reported, not used for the verdict): 6-month holding.
Periods by formation date: train 2010–2016, validation 2017–2020, holdout 2021 to latest complete.

## E015b — Congressional (House) purchases
Signal stock = at least one House member purchase with disclosed lower bound of at least $15,001,
filed in the 3 months before formation. Same portfolio and measure.
Periods: train up to 2018, validation 2019–2021, holdout 2022 to latest complete (subject to data
start date; report actual coverage).

**Pass rule (each).** Mean quarterly excess > 0 with Newey-West (lag 1) one-sided p < 0.05 in
validation; then the same in the holdout, run once. A pass leads only to a clean re-test with
point-in-time index membership and to forward paper trading, never straight to live use.

**Budget control.** Download script stops at 800 billable requests and on any HTTP 402.

## Addendum, 2026-12-02 (written before any return was computed)
Budget outcome: $16.08 of the $20 bought 995 requests. Insider data was fetched for 170 of 503
tickers, in S&P 500 list order (company name A through F, roughly). House data covers 2014 only.

- **E015a runs on the 170-ticker universe.** Benchmark = equal-weight of those same 170 tickers.
  Smaller universe means fewer signal stocks per quarter and less power; the 10-stock minimum stays.
  Tickers that errored (BRK.B, BF.B: HTTP 400) are excluded.
- **Operational definitions fixed now:** officer or director = `is_board_director` true OR a
  non-blank `title` (blank-title, non-director filers are mostly 10% holders and are excluded).
  Common stock = `security_title` not containing preferred, depositary, note, warrant, option,
  debenture or unit. Value = a single transaction's `transaction_value` >= 25,000.
- **Formation dates:** last trading day of Feb, May, Aug, Nov, from 2009-11 to 2026-08 (the last
  quarter with a complete 3-month hold ends 2026-11-30). Period assignment by formation year.
- **E015b is not run.** One year of House data cannot support a train/validation/holdout test. It
  stays pre-registered and untested; finishing the download would cost roughly $25 more.
