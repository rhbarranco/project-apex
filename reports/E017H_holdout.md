# E017H: holdout test of the frozen E017 formula

Verdict: **NOT SUPPORTED (holdout)**

Formula `add(slog(f_earn_yield_pit),sub(sq(f_earn_yield_pit),f_long_rate_chg12))`, frozen on 1881-1989 (sha256 ccbe5159914f). Decisions 1990-01-01 to 2023-04-01 (400 months); target: excess return in month t+2.

Primary: out-of-sample R² -0.0064; Clark-West t -0.09, one-sided p 0.537.
Expanding refit (same form): R² -0.0061, p 0.617.
By decade (R²): 1990s -0.008, 2000s -0.016, 2010s -0.005, 2020s 0.018

Long/cash rule: CAGR 0.098 vs buy-and-hold 0.102; Sharpe 0.49 vs 0.51; max drawdown -0.490 vs -0.490; invested 95% of months; Sharpe difference -0.02 (p 0.906).
