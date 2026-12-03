# Discovery methodology and evidence limits

## Search definition

The prototype is bounded symbolic regression: it enumerates expression trees and fits an intercept and one slope to each expression. It also discovers nonlinear feature interactions. It is not a genetic-programming system or an unrestricted equation solver.

Each of the market, SMB, and HML series supplies six inputs: lags 1, 2, and 5; trailing means over 5 and 20 rows; and 20-row population standard deviation. Every input for row t ends at row t−1. The target is the market excess return on row t. Percent source values are divided by 100. The first 20 rows are dropped for warm-up. All trading-day observations in the source are retained, including historical Saturday observations.

Training medians fill missing values. Training means and standard deviations produce standardized features, clipped to ±8. A training column containing no usable observations is rejected. Neither validation nor terminal observations determine those quantities.

The allowed operators are addition, subtraction, multiplication, square, tanh, signed log1p, and `div1p(a,b) = a/(1+abs(b))`. Every expression node is clipped to ±1,000,000. There are at most nine nodes, with no future-oriented operator or executable code evaluation. Seed 20261202 generates 4,096 syntactically distinct trees, beginning with single features and simple pairs. Commutative pairs are canonicalized. Algebraically equivalent or empirically correlated formulas may remain; 4,096 is a candidate count, not an independent-trial estimate.

Fold selection minimizes average relative MSE plus 0.0001 per tree node. Each relative MSE compares with that fold’s frozen training-mean prediction. The tree penalty does not count the common fitted intercept and slope. A fixed 64-expression batch bounds the main working matrices; subtree values are cached only within a batch.

## Validation chronology

| Purpose | Window | Fit data |
|---|---|---|
| Selection fold 1 | 1950–1959 | Earlier observations from July 1926 |
| Selection fold 2 | 1960–1969 | Earlier observations from July 1926 |
| Selection fold 3 | 1970–1979 | Earlier observations from July 1926 |
| Frozen engineering evaluation | 1980–1989 | Earlier observations from July 1926 |

The decision timestamp is the row’s midnight and the label end is 23:00 on that date, a modeling convention for this daily engineering exercise, not a verified exchange execution schedule. Training labels must end strictly before the next evaluation window begins; then the final five eligible training rows are removed. This supports longer overlapping labels as demonstrated by a 20-day synthetic label test. There is no training after an evaluation window, so an additional after-test embargo is unnecessary here. Prior validation observations can enter later training only after their labels have matured.

The selected expression, scale parameters, coefficients, and plan hash are saved before terminal scoring. An exclusive local access marker and non-overwriting result directory prevent accidental repeat execution. They are local safeguards, not tamper-proof custody or an external preregistration service. The plan was written before search in this session; it was not committed to an externally timestamped repository.

All choices were fixed before the financial score was seen. The reserved window lies inside Apex’s existing historical validation era. Historical knowledge and prior Apex experiments mean this is not a clean institutional holdout. The original 1990+ market boundary was respected.

## What the statistics mean

Forecast R² is `1 − MSE(model)/MSE(frozen training mean)`. The three selection-fold scores are selected on the same folds and are optimistically biased. The terminal comparison includes a zero-return baseline and ridge regression on identical inputs. No trading returns, transaction costs, turnover, capacity, or Sharpe ratios were calculated.

The reported 95% interval uses a paired circular block bootstrap of the terminal loss difference, 20 observations per block and 1,000 draws. It is conditional on the chosen model, does not repeat selection, and is not a familywise or false-discovery correction. It must not be described as proof that the discovered strategy is significant after testing 4,096 alternatives.

## Point-in-time data controls

The macro reader preserves observation period, vintage ID, value, entity, and availability time. For a query date it selects the most recent eligible vintage separately for each observation period. It rejects unknown availability, naive query timestamps, and ambiguous same-time revisions. It does not substitute the newest full-history column.

Monthly real-output vintages are treated as usable only at the first day of the following month, UTC. This intentionally coarse convention avoids inventing an exact release hour. It is not verified release-time precision. Compute growth from observations in a compatible vintage and consistent units; real-dollar levels from different base years must not be compared directly. The reader is a reference implementation that scans a DataFrame, not an optimized production store.

## Conditions before scientific promotion

Claude should preregister a finite candidate family and all transformations, preserve every attempted family and rerun, and select only inside the training/validation layers. For search-adjusted inference, implement a block-resampled null that reruns the entire selection procedure, with serial dependence and null construction justified for the target. Across separately claimed hypotheses, use an explicit multiplicity procedure and record all trials. Neither procedure is implemented here.

Then use data with supported historical availability, a fixed universe including delisted securities where relevant, and realistic execution and costs. Compare with Apex’s applicable baseline under its unchanged gates. Any later holdout access must go through Apex’s existing guard and preregistration process. Forward paper predictions with recorded timestamps provide the next genuinely new observations. No automatic promotion should follow from this package.
