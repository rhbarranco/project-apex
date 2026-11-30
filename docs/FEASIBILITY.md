# Feasibility Assessment (2026-11-30)

## Bottom line
A rigorous, honest research institution is feasible. Beating leading hedge funds is not a near-term
expectation, and the system is designed to say so when the evidence says so. The realistic edge
for a small, well-run system is discipline: avoiding the overfitting, look-ahead, and survivorship
errors that make most retail and many academic backtests worthless.

## Constraints
| Constraint | Effect | Mitigation |
|---|---|---|
| Free data is mostly index-level; stock-level history with delisted firms is paid (CRSP/Compustat) | Cannot yet test stock selection without survivorship bias | WRDS via university; until then, index/macro research only |
| Build environment reaches only GitHub/PyPI | Most data sites unreachable from the shell | GitHub mirrors, connectors, user-supplied files |
| Market efficiency in large-cap US index | Expected predictability is small | Use long history, strict tests, focus on risk control as much as return |
| Few independent long-horizon observations (~15 non-overlapping decades since 1871) | Long-horizon claims are statistically weak by construction | Report effective N; never claim significance the data can't support |
| LLM knows historical outcomes | Historical "reasoning" by the model is not a blind test | Pre-registration, holdout guard, and above all forward predictions |
| Compute: 2 CPUs, 7 GB RAM | Fine for monthly/daily research; not for large deep-learning sweeps | Rent compute only when a validated idea needs it |

## What would materially change feasibility
1. WRDS (CRSP + Compustat) access: unlocks survivorship-free cross-sectional research.
2. A funded fundamentals/price API (Financial Datasets or similar): current data for live forecasts.
3. Time: a credible forward track record needs years, not sessions.
