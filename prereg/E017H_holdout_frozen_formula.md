# E017H — One-time holdout test of the frozen E017 formula (1990–2023)

**Written before any 1990+ data is evaluated. Requires the owner's explicit approval before running.**

**Frozen model.** `results/E017/frozen_model.json` (sha256 ccbe5159…), fitted on decisions
1881-01 to 1989-10: formula `add(slog(f_earn_yield_pit), sub(sq(f_earn_yield_pit), f_long_rate_chg12))`,
training-only scaler, intercept 0.002485, slope 0.001807. Nothing is refitted or reselected.

**Holdout.** Decisions 1990-01 to 2023-04 (labels, month t+2, end by 2023-06, Apex's holdout end).
Same inputs and target construction as E017.

**Primary test.** Out-of-sample R² of the frozen forecast versus the frozen 1881–1989 training mean,
with the Clark–West (2007) one-sided test (Newey–West lag 3). Pass: R² > 0 and p < 0.05.

**Secondary (reported, not used for the verdict).** (a) Same formula with intercept and slope refit
on an expanding window each month (form fixed). (b) A long/cash rule: hold the S&P when the frozen
forecast of month t+2 excess return is > 0, else cash at the long rate; Sharpe vs buy-and-hold with
the paired stationary bootstrap; 10 bps costs. (c) Results by decade.

**Context recorded in advance.** E008 found that valuation and interest-rate changes did not time the
market after 1990. The leading theme of E017's top candidates (12-month change in the long rate,
earnings yield) overlaps those inputs, so a holdout failure would be consistent with prior evidence.

**After the test.** Pass: start forward paper forecasts in the prediction ledger; no real money.
Fail: E017's family is closed; the formula is recorded as a historical association only.
