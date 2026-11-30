# E007 — Historical analog engine ("history rhymes")

**Written before running.** Hypothesis: market states that resemble past states are followed by
returns that resemble what followed those past states.

**State vector (PIT, end of month t), 10 variables:** mom1, mom3, mom12, SMA10 gap, 6m volatility,
drawdown from 24m high, log CAPE, long rate, 12m change in long rate, PIT 12m inflation.
Each variable is standardized with its expanding mean and std (data up to t only).

**Forecast.** Find the K = 20 past months s whose state is nearest (Euclidean distance) to month t,
using only months whose outcome was already known at t. Forecast = mean outcome of those 20 analogs.
- h=1: outcome = total return of month s+2; eligible s <= t-2.
- h=12: outcome = total return over s+2..s+13; eligible s <= t-13.

**Benchmark.** Expanding historical mean of the same outcome over eligible months.

**Primary hypothesis (each horizon).** Out-of-sample R² > 0 with Clark-West one-sided p < 0.05
(HAC lags 3 for h=1, 18 for h=12) in validation (1950–1989) AND holdout (1990–2023-06).

**Secondary.** h=1 long/cash rule (long when the analog forecast > 0) vs buy-and-hold, net Sharpe.

**Holdout.** Once per horizon, only with the owner's approval.
