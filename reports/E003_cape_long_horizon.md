# E003 — PIT CAPE vs 10-year real total returns (expanding OOS)

**Verdict:** NOT SUPPORTED

| window | origins | OOS R² | RMSE model | RMSE hist. mean | Clark-West p | ~indep. obs |
|---|---|---|---|---|---|---|
| pre_validation_oos (1923-04–1949-12) | 321 | 0.094 | 0.0512 | 0.0538 | 0.142 | 2.7 |
| validation (1950-01–1989-12) | 480 | 0.362 | 0.0498 | 0.0623 | 0.001 | 4.0 |
| holdout (1990-01–2013-05) | 281 | -0.178 | 0.0541 | 0.0499 | 0.132 | 2.3 |

Caution: Clark-West p-values use Newey-West with 120 lags on overlapping 10-year outcomes. With only a handful of independent decades, HAC standard errors are badly sized and these p-values overstate confidence. Treat OOS R² sign and stability as the evidence, not p.

Full-sample (descriptive) slope: -0.0689 annualized real return per unit log CAPE.

Expanding-window slope by decade of forecast origin: {'1923': 0.04414112935612337, '1933': -0.06201029811783499, '1943': -0.06409940803821133, '1953': -0.06681366954953567, '1963': -0.07754416115560736, '1973': -0.07420172915678677, '1983': -0.08876100632957049, '1993': -0.0883805927872683, '2003': -0.08405137320289095, '2013': -0.07839486206879444, '2023': -0.06939487268959393}
