# Master Development Roadmap

Each phase ends only when its exit test is met. Ambition is in the later phases; claims are not.

## Phase 0 — Infrastructure (DONE, session 1)
Data vintaging, PIT features, backtester, validation stats, hash-chained registries, pre-registration,
integrity tests. **Exit test:** no-look-ahead test passes; first experiments recorded. ✔

## Phase 1 — Index-level research program (current)
- Finish E004b + multiple-testing audit.
- Refresh Shiller fundamentals past 2023-06; add T-bill (TB3MS), CPI, VIX, credit spreads.
- Regime detection: hidden-Markov / threshold models on volatility, trend, rates, credit; test whether
  conditioning on regime improves drawdown control out of sample.
- Event database: dated wars, elections, crises, policy shocks, linked to market behavior.
- Start the prospective prediction ledger (monthly), with a climatology baseline to beat.
**Exit test:** at least 12 months of forward predictions logged and scored; every model compared to baseline.

## Phase 2 — Cross-sectional (stock-level) research
Requires survivorship-free data. Factor replication (value, momentum, quality, low-vol) with
post-publication decay measured; accounting-anomaly and fraud-risk screens (accruals, Beneish M-score)
tested as predictors of crashes. **Exit test:** replicate known factor results within published ranges
before attempting anything original.

## Phase 3 — Integration
Text/sentiment (Bigdata.com), political/legal intelligence, portfolio construction with explicit
exposure, concentration, and loss limits, and a kill switch. Evolution engine for the model population,
with promotion only through Phase-1 gates.

## Phase 4 — Paper trading
Minimum 24 months of logged paper trading with realistic costs before any live-trading proposal.
No real-money execution without the owner's explicit authorization.

## Phase 5 — Interface
Dashboard over the registries: predictions, failures, model performance vs benchmarks.
