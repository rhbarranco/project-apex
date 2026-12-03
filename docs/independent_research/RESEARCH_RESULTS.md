# Project Apex research results

The standalone discovery engine works on real public data and has a measured local throughput. It does not establish a deployable investing advantage. The most useful deliverables are the reusable search engine, verified temporal safeguards, actual macro-vintage reader, and source-by-source acquisition plan.

Prepared December 2, 2026. Read alongside [the methodology](METHODOLOGY.md), [data catalogue](DATASETS.md), and [Claude handoff](CLAUDE_HANDOFF.md).

## Evidence status

| Claim | Status |
|---|---|
| Existing architecture and interfaces | Read from the authorized Desktop copy; no repository scripts were run |
| Free source availability | Primary documentation inspected; only French factors and Philadelphia real-output samples downloaded |
| Formula engine | Implemented and run with 4,096 candidates |
| Leakage safeguards | 13 final integrity tests passed, including future-data poisoning, label purging, revision visibility, and frozen preprocessing |
| Actual PIT example | 734 real macro vintages parsed and historical as-of lookups exercised; availability remains month-level and conservative |
| Investment edge | Not verified; revised factors and historical research exposure prevent a clean economic claim |
| Claude integration | Interfaces and adoption sequence documented; no code merged or repository ledger changed |
| Production event intelligence | Designed only; no SEC, news, legislative ingestion or entity mapping pipeline implemented |

## Measured throughput

| Measurement | Result |
|---|---:|
| Usable market observations | 17,064 |
| Lagged numerical inputs | 18 |
| Candidate expression trees | 4,096 |
| Candidate/fold fits | 12,288 |
| Complete three-fold search | 1.792 seconds |
| Candidates per second for the whole three-fold search | 2,286 |
| Candidate/fold fits per second | 6,858 |
| Logical row/formula evaluations | 147,668,992 |
| Load and trailing-feature construction | 0.874 seconds |
| Entire benchmark process | 18.629 seconds |
| Peak process resident memory | 344.0 MiB |

These are one measured run, not an average or a capacity guarantee. Search timing includes fold preprocessing, bounded formula evaluation, coefficient fitting, and scoring; it excludes data loading, terminal evaluation, result serialization, and macro processing. Total process time includes those stages plus bootstrap and the synthetic recovery control; network download time is excluded. Logical row/formula evaluations count top-level expressions over fit/evaluation rows, not floating-point operations or unique source rows.

Hardware/software observed: arm64 Mac, 12 logical CPUs, Python 3.9.6, NumPy 2.0.2, pandas 2.2.3. Three common numerical-library thread limits were set to one. Actual CPU scheduling was not measured, and no GPU, distributed workers, or paid compute was used. Memory is whole-process peak, including workbook parsing, not search-only memory.

## Historical forecast check

The input sample spans 1926-07-27 through 1989-12-29. It is a current revised French-factor snapshot. All input features use earlier source rows, but actual historical factor-publication availability is unverified. This is temporal validation of the algorithm on the supplied snapshot, not certification that those inputs were tradable at the time.

The selected tree is:

```text
div1p(slog(market_lag1),sq(market_mean5))
```

Here `slog(z) = sign(z) * log(1+abs(z))` and `div1p(a,b) = a/(1+abs(b))`. Inputs are standardized with training-only parameters. The fitted forecast is an intercept plus a slope times this tree. Despite searching cross-feature combinations, the selected expression uses only lagged market-return information. Its exact coefficients and normalization are in `frozen_model.json`.

| Selection window | Training rows | Validation rows | Selected formula R² versus training mean |
|---|---:|---:|---:|
| 1950-01-03 to 1959-12-31 | 6,918 | 2,598 | 3.1759% |
| 1960-01-04 to 1969-12-31 | 9,516 | 2,489 | 5.8428% |
| 1970-01-02 to 1979-12-31 | 12,005 | 2,526 | 6.6032% |

These selection scores are biased upward by choosing among thousands of candidates on the same windows. They are not independent confirmations.

The fixed engineering evaluation used 2,528 observations from 1980-01-02 through 1989-12-29. No fitting or formula selection used those target observations.

| Forecast | Mean squared error | RMSE in daily return units | R² versus frozen training mean |
|---|---:|---:|---:|
| symbolic | 0.0000918037 | 0.9581% | 1.4315% |
| mean | 0.0000931370 | 0.9651% | 0.0000% |
| zero | 0.0000932410 | 0.9656% | -0.1117% |
| ridge | 0.0000920724 | 0.9595% | 1.1430% |

The symbolic model reduced mean squared error by about 1.43% relative to the training-mean forecast. This is a relative forecast-error improvement, not a 1.43% investment return. Its advantage over the linear baseline is small and has not received a separate inferential test.

A paired 20-row circular block bootstrap gave an MSE-improvement interval of [3.732e-07, 2.261e-06], using 1,000 draws. It is conditional on the chosen model and **not adjusted for the complete search or previous historical research**. It is not a promotion gate. No strategy returns, Sharpe ratios, costs, or executable allocations were calculated. The 1980s window is within Apex’s already exposed validation era, and the original 1990+ market boundary was not used for scoring.

## Actual macro vintage processing

The public real-output workbook yielded 142,807 numeric fact/vintage cells across 734 columns. Normalization took 5.691 seconds. The reference as-of function completed 288 monthly historical queries in 10.082 seconds, or 28.6 queries per second.

The queries cover January 1966 through December 1989 and select only vintages eligible by each query timestamp. The workbook includes later vintages, including values whose conservative eligibility is in the future relative to retrieval; those are excluded from these historical queries. Raw values preserve the publisher’s original basis. Base-year/concept changes mean real-dollar levels across vintages must not be compared as if they had identical units. No macro predictive model was evaluated.

The implementation deliberately uses a simple DataFrame scan and sort for each as-of query. An indexed or partitioned store should be considered for production, but no optimized speed claim has been measured. Sample query provenance and revisions are saved beside the benchmark report.

## Integrity and reproducibility

The final suite checks causal feature truncation, poisoning future values and labels, excluding the target row from features, train-only scaling, purging long overlapping labels, invalid date rejection, revision-time and entity filtering, ambiguous/unknown availability rejection, deterministic bounded expressions, real-file parsing and cutoff, and numerical baseline behavior.

The planted synthetic control recovered `mul(x0,x1)` with R² 0.9954. That verifies the engine can recover a simple designed interaction; it is not evidence of discovering a financial law. The synthetic search is explicitly separated from the market experiment.

Raw downloads have URLs, retrieval times, sizes, and SHA-256 hashes in `data/manifest.json`. The run saved its plan before searching and its model before terminal scoring. Every candidate is retained in `candidate_ledger.jsonl`, including candidates that failed to improve the baseline. This is local reproducibility evidence, not externally timestamped preregistration.

The initial ridge baseline calculation emitted floating-point warnings from native matrix multiplication, although its outputs were finite. The final implementation uses mathematically equivalent explicit contractions. An independent arithmetic check found a maximum prediction difference of 1.722e-16, below 1e-12, without repeating the search or scoring new terminal labels. Original benchmark source and hashes are preserved; `numerical_audit.json` documents the change. Timing refers to the original measured run.

## What Claude can use next

Use the grammar, validation utilities, tests, and vintage-reader pattern as isolated reference modules. Adopt them only through Apex’s existing preregistration, provenance, ledger, and validation processes. Start with a small, auditable public data adapter before expanding searches. Preserve all trial counts and failures; add justified full-search multiplicity controls and forward paper scoring before any predictive or portfolio promotion.

No original repository file was edited by this work. No credentials, paid services, or trade execution were used. The final package remains separate and self-contained.
