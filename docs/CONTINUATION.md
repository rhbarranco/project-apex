# Continuation note (Phase II) — checkpoint 2026-12-03

For any person or model resuming without chat history. Branch `phase2` on github.com/rhbarranco/project-apex.
`main` is production (scheduled tasks use it); nothing in this checkpoint changes `main`, live rules,
holdout definitions or schedules.

## State in one paragraph
Milestone 1 is done (audit `docs/PHASE2_AUDIT.md`, package verified). Milestones 2–4 have their first
tested increments: point-in-time fact contract (`apex/pit.py`), Philadelphia Fed RTDSM adapter
(`apex/data/rtdsm.py`), byte-identical import of the package's symbolic grammar (`apex/discovery/`),
and a durable queue (`apex/queue.py`). One bounded batch ran through the queue: **E017**, a 4,096-formula
search for month t+2 S&P excess returns, 1881–1989, with a full-search circular-shift null (B = 199).
It **passed its pre-registered validation gates** (search-adjusted p = 0.010), then **failed its one-time
holdout** (E017H, approved by the owner 2026-12-03): out-of-sample R² -0.64% over 1990–2023, Clark–West
p = 0.54; the long/cash rule earned 9.8%/yr vs 10.2% buy-and-hold. The E017 family is closed.

## Update 2026-12-04
E018 (earnings surprise drift, pre-registered at 2c764fd before prices were pulled) failed validation:
+0.17%/month before costs, -0.23% after 40 bps/month (NW t -1.04). New raw data: Bigdata.com earnings history
(46,483 rows) and month-end closes 2000-2026 for 499 current S&P 500 members (data_manifest 14-15).
Data quirk: Bigdata daily prices return nothing when a request starts before 2000-01-01.
Open defect: the daily check still has not pushed a commit to GitHub (runs 12-02 and 12-03); its push
notification text holds the error. Live Log updates do work.

## Evidence (implemented and tested)
| Item | Evidence |
|---|---|
| Package integrity | 36 files match PACKAGE_MANIFEST.sha256. Its 13 tests pass in an isolated venv (numpy 2.5.5, pandas 2.3.3, 10.6 s). Under pandas 3.0 one TEST errors (mutates a read-only array); module code unaffected; equivalent test added with a copy. ZIP-level hash in the brief not checkable (only the unzipped folder was supplied). |
| Disclosed upstream change | Shipped `validation.py` differs from the reference run's copy in ridge arithmetic only; the package's `numerical_audit.json` documents max prediction difference 1.7e-16. |
| Tests | 31 pass (`python3 -m pytest -q tests/`): no-look-ahead, ledger tamper, live rule, PIT contract (revision, poisoning, unknown availability, operational mode), RTDSM vs upstream as-of equality on 3 dates, upstream hash lock, queue interruption/resume equality, idempotence, locks, failure and budget recording. |
| Ledgers | experiments 23 (E017 recorded, validation stage), data_manifest 13 (RTDSM, French added), holdout_access 10 (unchanged). All chains intact. |
| E017 resources (measured, cloud shell, 2 CPUs, BLAS threads 1) | Real search 0.66 s for 16,384 candidate-fold fits on 1,306 monthly rows x 13 inputs; 199 null searches 127.1 s; 3,276,800 candidate-fold fits total, about 25,700 per second; peak RSS 164 MB. One run, not a throughput distribution. |
| E017 accounting | 4,096 formulas in one family (correlated); null fits are calibration, not trials. Added to `experiments/z_multiple_testing.py` TRIALS. |

Key hashes (sha256 prefixes): pit.py d61bf060, queue.py 9d2d8e32, rtdsm.py c6e4af85, e017 runner
9cc14dc5 (job executed at commit f48112d; the later edit only fixed a report-formatting KeyError after
the job had completed; the job was not rerun), E017 prereg 7cdb6bce, E017H prereg a2d8c542,
frozen_model ccbe5159, candidate ledger 6da1d0b0.

## E017 result and its limits
Winner `add(slog(EY), sub(sq(EY), dLongRate12))`: fold relative MSE 0.955, 0.966, 0.987, 0.925
(1950s–1980s), i.e. about 2.5–7.5% lower squared error than the historical mean; ridge 1.01–1.59 and
dividend-yield OLS 0.97–1.01. The top 50 formulas mostly use the 12-month change in the long rate and
its level. Limits: 1950–1989 is Apex's validation era and was viewed by earlier experiments (E006, E008),
so the theme was not chosen blind; forecast error is not portfolio return; E008 found rate changes did
not time the market after 1990, so holdout failure is plausible. The circular-shift null assumes the
alignment, not the series' own dynamics, carries any signal.

## Failed or incomplete work
- 2026-12-02 daily check did not push to GitHub (Live Log did update). Prompt fixed 2026-12-03; verify
  `git log origin/main` after the 2026-12-03 4:45pm CT run.
- SEC, FRED, ALFRED, GDELT, GovInfo, Ken French, Philadelphia Fed: unreachable from both shells (HTTP 000).
- Not built: stock-level PIT panel, delisting/membership history, event pipeline, dashboard, source
  marginal-value tests, a resident background worker (the queue runs when invoked; no process persists).
- Queue lock removal uses unlink, which the owner's Mac connected folder refuses; run the queue in the
  cloud workspace or a local clone.

## Restart instructions
1. `git clone https://github.com/rhbarranco/project-apex && git checkout phase2`
2. `python3 -m pytest -q tests/` (expect 31 pass) and verify ledger chains.
3. E017H is done (holdout_access record E017H #1). Do not rerun it or reopen the E017 family without a
   new pre-registration that counts it.
4. Next increments: an SEC Form 4 or FRED-MD adapter from owner-downloaded files; a stock-panel
   date-group splitter with joint purging; then source ablation tests.
