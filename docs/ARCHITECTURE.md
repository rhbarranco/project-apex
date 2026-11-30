# Architecture

## Design principles
1. **Evidence gates, not opinions.** Statistical validation and model auditing are code that can
   block a model, not LLM agents that can be persuaded.
2. **Provider independence.** All knowledge lives in plain files (CSV, JSONL, Markdown, Python) in git.
   Any future model, human, or AI can inherit it. Claude is the initial architect, not a dependency.
3. **Immutability.** Data vintages, experiment records, holdout access, and predictions are append-only
   and hash-chained. Failures are kept.
4. **Point-in-time everything.** Every feature carries a publication lag; every backtest has an
   execution lag; a truncation test enforces it.

## Layers
```
L5  Interface          (later) dashboard over registries; analytical substance first
L4  Portfolio & risk   (Phase 3) sizing, exposure/concentration/loss limits, kill switch
L3  Model population   baselines now; evolution engine later (promotion only via L2 gates)
L2  Validation gates   holdout guard, PSR/DSR, bootstrap, OOS R², multiple-testing audit
L1  Research engine    pre-registration -> experiment -> record -> report
L0  Data               acquire (vintaged, hashed) -> clean -> point-in-time features
     Registries        data_manifest, experiments, holdout_access, audits, predictions (all hash-chained)
```

## Mapping to the 20 "agents" in the founding directive
Most are best implemented as modules with measurable outputs, not as separate LLM personas.
Multiple LLM agents built on one model are **not independent evidence**; their agreement is weak signal.

| Directive agent | Implementation | Status |
|---|---|---|
| Statistical Validation, Independent Model Auditing | `apex/stats.py`, holdout guard, `z_multiple_testing.py` (code gates) | built |
| Quantitative Research | `experiments/` + `prereg/` workflow | built |
| Market History | Shiller 1871– data layer; event database | partial |
| Technical Analysis | price features (`f_mom*`, `f_sma10_gap`) | partial |
| Macroeconomic Analysis, Regime Detection | rates now; CPI/VIX vintaged; regime models | planned (Phase 1) |
| Corporate Valuation, Financial Statements, Fraud/Accounting Anomaly | needs stock-level fundamentals | planned (Phase 2) |
| Sentiment, Behavioral | Bigdata.com connector; text models | planned (Phase 3) |
| Political, Legal/Regulatory, Geopolitical | event database tagged to dates | planned (Phase 3) |
| Portfolio Construction, Risk Management | L4 | planned (Phase 3) |
| Contrarian Research | adversarial step: every SUPPORTED result gets a pre-registered attempt to break it | process defined |
| Chief Investment Intelligence | aggregation of only gate-passing signals | not started (nothing has passed) |

## Repository layout
```
apex/            library (config, data, backtest, stats, ledger)
experiments/     one script per pre-registered experiment
prereg/          hypotheses, written and committed before running
registry/        append-only hash-chained JSONL records
reports/         generated Markdown results
data/raw/        immutable source vintages (sha256 in filename)
tests/           integrity tests (no look-ahead, ledger tamper detection, timing)
docs/            architecture, roadmap, feasibility, data registry, methodology
STATE.md         master state; read first
```
