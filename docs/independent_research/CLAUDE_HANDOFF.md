# Integration handoff for Claude

This package is a separate research contribution for Project Apex. It contains an implemented symbolic discovery engine, a measured engineering benchmark, a real macro-vintage adapter, and a sourced data catalogue. Keep the existing repository, ledgers, research gates, and live rules authoritative. No repository changes have been made by this work.

## Architecture actually observed

The user authorized read-only inspection of `/Users/ryanbarranco/Desktop/Project Apex`. The inspected files describe a Python/plain-file architecture: L0 data, L1 research, L2 validation, L3 model population, later portfolio/risk and interface layers. Exact inspected-file hashes and observation time are in `architecture_observation.json`; this is a local snapshot, not proof of the current cloud branch.

| Observed interface | Proposed integration |
|---|---|
| `apex/data/acquire.py`, raw vintages and `data_manifest` | Add public-source adapters through the existing provenance machinery. Keep original bytes and historical knowledge timestamps. |
| `apex/patterns.py` | Consume already constructed PIT feature matrices. Keep the new grammar independent of data access. |
| `apex/config.py` | Keep configured market splits unchanged. The prototype’s 1980s evaluation is an engineering check within Apex’s validation era. |
| `experiments/common.py` | Add a new preregistered experiment wrapper with explicit dataset hashes; do not inherit the helper’s Shiller-only hash blindly. |
| `apex/ledger.py` | Append adopted experiment records through the existing API, never by copying standalone JSONL into a hash chain. |
| `apex/stats.py` and multiple-testing audit | Apply the established gates and account for the entire searched family, including failed searches and reruns. |
| `scripts/live_signal.py` | No change proposed from these results. No live promotion is supported. |

Observed state notes report an existing 95-pattern discovery experiment, one-time holdout controls, an original 1990+ market holdout, and failed forecast tests despite historical associations. The new contribution is a broader symbolic grammar and reproducible timing, not a replacement of those research conclusions. These state-file claims were read, not independently rerun or audited. The state file contains older sections that conflict with later updates; reconcile it before importing any status assertion.

## Implemented interfaces

`features(frame)` constructs the benchmark’s trailing inputs. `generate(n_features, budget, seed)` returns typed expression trees. `search(X, y, expressions, folds)` returns per-candidate fold scores, ranking, and timing. `fit_expression` returns a fitted training scaler, intercept, and slope. `predict` evaluates the frozen expression without fitting. `Expr.from_json` reconstructs only supported operators.

All arrays use rows as observations, columns as ordered features, and decimal target returns. `feature_names` must match the model’s saved order. Expressions operate on training-standardized, clipped values, not raw values. Use the serialized scaler and both clipping conventions when implementing another runtime. Missing training columns fail; a full production inference schema validator remains to be added.

`read_routput(path)` reads the downloaded workbook into a long fact table. `asof_observations(facts, decision_at, series, entity)` returns the latest eligible revision for each observation period. It does not choose the desired forecasting horizon, compute growth, or merge to securities. Growth should be computed using a coherent selected vintage, not by comparing differently rebased real-dollar values.

## Proposed data contract

The reference adapter implements the core fields below. Production fields marked “add” are design requirements, not implemented evidence.

| Field | Meaning |
|---|---|
| `entity_id`, `feature`, `observation_period` | Stable entity/series and period being measured |
| `value`, `vintage_id`, `period_end` | Source value, revision identity, and economic period |
| `available_at`, `availability_basis` | Conservative UTC knowledge cutoff with its evidence/convention |
| `published_at` — add | Source’s actual publication/dissemination timestamp, when supported |
| `retrieved_at` — add per row/file link | When our process acquired the bytes |
| `source_sha256`, `source_record_id` — add | Link every value to immutable original evidence |
| `units`, `dimensions`, `parser_version` — add | Prevent incompatible measures from being merged |
| `security_id`, `mapping_available_at` — add for stocks | Dated issuer-to-security relationship |

A reconstructed historical-information experiment uses supported historical `available_at`; an operational replay uses `max(available_at, retrieved_at)` plus processing delay. State which mode each run uses. Unknown publication times must not be replaced with period ends. End-of-period membership and corporate-action adjustments require the same historical discipline.

Recommended training-panel fields are `decision_at`, ordered numeric inputs, target, `label_start`, `label_end`, entity, feature provenance, and data-quality flags. The split function checks label ends and time order. The prototype is a single-series experiment; a stock panel requires date-group splits, entity-safe joins, and joint purging of overlapping label intervals. Those panel facilities are not implemented.

## Proposed experiment wrapper

The following is an integration outline, not code executed against Apex:

```python
# Create a new, unoccupied experiment ID in the owning repository.
# Commit its hypothesis, finite search budget, data definitions and gates first.
X, y, decisions, label_ends, provenance = build_point_in_time_panel(...)
folds = make_training_validation_folds_without_holdout(...)
candidates = generate(X.shape[1], budget=4096, seed=20261202)
discovery = search(X, y, candidates, folds)
# Record all candidate attempts and all source/code/preregistration hashes.
# Freeze a candidate or decline promotion according to the declared rule.
# Only a later authorized holdout run uses ledger.holdout_guard(...).
```

The standalone plan is not an Apex preregistration. Do not assign it an existing E-number or call the 1980s window a new holdout. The candidate ledger contains 4,096 searched trees plus three baseline families; synthetic recovery searches are engineering controls. Count the search history explicitly, without pretending every correlated tree is an independent trial or ignoring the search altogether.

## Adoption sequence and acceptance conditions

1. Run the included tests in a separate environment and inspect source hashes, the full ledger, and the limitations. The reference output is already supplied; reproducing it does not create fresh evidence.
2. Choose one public data adapter. RTDSM has a working reference; SEC Form 4 is a useful planned complement to the existing insider experiment. Validate historical availability against a small set of original releases before expanding ingestion.
3. Add the grammar as an optional L1 module through a reviewed change. Keep L2 gates and all portfolio/live code unchanged. Route production records through the existing ledger API.
4. Preregister one scientifically justified target and finite family. Add full-search null calibration or another justified multiplicity method, stronger baselines, and leakage tests for the actual data source. Do not tune based on this package’s terminal score.
5. If a candidate survives, register prospective paper forecasts and score them after outcomes mature. Trading authorization and implementation are outside this package.

Before promotion, verify real release times, security history where relevant, data rights for intended use, forecast calibration, regime stability, costs and execution assumptions, multiplicity accounting, and untouched evaluation governance. The observed 1.43% MSE reduction does not meet these requirements by itself.

## Remaining work

No production SEC/GDELT/GovInfo pipeline, event-to-company mapping, stock-level PIT panel, complete market-data license assessment, adaptive evolutionary search, distributed benchmark, full-search significance test, or trading backtest was completed. The macro join is intentionally simple and scans a DataFrame; indexing and incremental materialization are likely useful, but speedups have not been measured. All stated throughput refers only to the recorded local benchmark.
