# Project Apex

A research institution for financial prediction, built to find out what is actually predictable
and to say so plainly when nothing is.

**Start here:** `STATE.md` (current status, results, next actions).

## Quick start
```bash
pip install pandas numpy scipy scikit-learn statsmodels pytest
python3 scripts/fetch_all.py          # new data vintages (identical bytes are not re-stored)
python3 -m pytest -q tests/           # integrity tests: no look-ahead, ledger tamper detection
cd experiments && python3 e001_e002_trend_rules.py   # debug run: train/validation only
```
Holdout results are produced only with `APEX_HOLDOUT=1`, once per pre-registered experiment,
and every access is permanently logged.

## Research workflow
1. Write the hypothesis in `prereg/` and commit it **before** running anything.
2. Debug on train/validation only.
3. Commit the code, then run once with `APEX_HOLDOUT=1`.
4. Results go to `registry/experiments.jsonl` (hash-chained) and `reports/`. Failures stay.
5. Update `STATE.md`.

## Docs
`docs/ARCHITECTURE.md` · `docs/ROADMAP.md` · `docs/FEASIBILITY.md` · `docs/DATA_REGISTRY.md`
