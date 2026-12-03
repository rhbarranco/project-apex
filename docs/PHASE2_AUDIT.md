# Phase II audit (Milestone 1)

Date: 2026-12-03. Brief: `docs/briefs/2026-12-02_Phase2_Master_Instructions.pdf` (sha256 d5cf5621…).
Work happens on branch `phase2`; `main` stays the production branch the scheduled tasks use.

## Repository and runtime state (verified today)

| Item | Finding |
|---|---|
| Branches | `main` (production, GitHub rhbarranco/project-apex), `phase2` (this work). No uncommitted work on main. |
| Tests | 9 pass (no look-ahead, ledger tamper, timing, live rule v1/v2). |
| Ledgers | experiments 22 records, holdout_access 10, data_manifest 11, audits 1, model_portfolio 1, signals 1; all chains intact. |
| Scheduled tasks | Daily check (weekdays 4:45pm CT) and weekly briefing (Sun 6:41pm CT) enabled. |
| Defect found | The 2026-12-02 daily check updated the Live Log but pushed **no commit** to GitHub. Likely cause: no git identity in the fresh session. Prompt fixed 2026-12-03 (inline identity, push to HEAD:main, verify commit, report exact error). Confirm after the 2026-12-03 run. |
| Hygiene | Committed `__pycache__` files removed from the index on `phase2`. |
| Compute | Cloud shell: 2 CPUs, 7 GB RAM, ~30 GB free disk, Python 3 with numpy, pandas 3.0, scipy, scikit-learn. Mac VM shell: 4 CPUs. No GPU. |
| Network | Both shells reach only GitHub and PyPI. SEC, FRED, Philadelphia Fed, GDELT, GovInfo, Ken French: refused (HTTP 000). Bigdata.com and Financial Datasets work only through Claude connectors. |
| Companion package | Received 2026-12-03 as an unzipped folder; 36 files verified; 13 tests pass in isolation. See docs/CONTINUATION.md. |

## Component inventory

| Layer | Component | Status | Evidence / gap |
|---|---|---|---|
| L0 data | Vintaged raw files + SHA-256 manifest | implemented | `apex/data/acquire.py`, `registry/data_manifest.jsonl` |
| L0 data | Machine-readable source registry | partial | `registry/sources.json` created today (11 sources, statuses tested); no automated freshness checks yet |
| L0 data | Common PIT fact contract (entity_id, available_at, vintage_id, …) | missing | Current panels use fixed lags, not per-fact availability |
| L0 data | Philadelphia Fed vintage reader | implemented and tested | `apex/data/rtdsm.py` (2026-12-03), as-of equals upstream on 3 dates |
| L0 data | SEC / FRED-MD adapter | blocked | Network allowlist; would need owner downloads |
| L0 data | Historical stock universe with delistings | missing | Only current constituents (survivorship-biased; flagged in E014/E015a) |
| L1 research | Pre-registered experiments E000–E016 | implemented | `prereg/`, `experiments/`, `reports/` |
| L1 research | Symbolic expression search | implemented and tested | `apex/discovery/` byte-identical upstream; E017 run |
| L1 research | Durable experiment queue / local worker | partial | `apex/queue.py` tested (resume, locks, budgets); no resident worker process |
| L2 validation | Holdout guard, hash-chained ledgers | implemented | `apex/ledger.py` |
| L2 validation | NW t, bootstrap Sharpe diff, PSR/DSR, OOS R², Clark-West, Holm/BH | implemented | `apex/stats.py`, E006, Z audit |
| L2 validation | Search-wide null (repeat whole selection) | implemented (E017) | Circular-shift rerun of the full search, B=199; not yet a shared utility |
| L2 validation | Purge/embargo for overlapping labels | partial | Handled ad hoc (NW lags, skip months); no shared utility |
| L2 validation | Calibration checks | partial | Brier score in live predictions; no reliability curves |
| L3 models | Model population / champion-challenger | missing | One live rule (E001/E010) |
| Live | Month-end trend rule, prediction ledger, Live Log, scheduled tasks | implemented | `scripts/live_signal.py`, Live Log doc |
| Events | GDELT / government event slice, entity linking, event studies | missing / blocked | Network; Bigdata.com news search works only in chat |
| Interface | Dashboard over registries | missing | Live Log doc only |

## Findings carried forward (unchanged)

17 pre-registered ideas tested; none beats SPY buy-and-hold with statistical confidence. Trend rules
(E001, E016) cut crash drawdowns but lag in rising markets. See `STATE.md`.

## Blockers needing the owner

1. Upload `project-apex-independent-research.zip` (attach it in chat, or put it in the Project Apex folder).
2. Free public sources (SEC, FRED, Philadelphia Fed, Ken French) are unreachable from both shells. Options:
   the owner downloads specific files by browser into `data/incoming/`, or an administrator widens the
   egress allowlist. Nothing is bypassed.

## Next steps (in brief order)

- M1 finish: verify the ZIP hashes and run its tests in isolation once received.
- M2: common fact contract + PIT as-of join with tests (no network needed); adapt the Philadelphia Fed
  reader from the ZIP; first free adapter from owner-downloaded files.
- M3/M4: local experiment queue with budgets and checkpoints; search-wide null before any large search.
