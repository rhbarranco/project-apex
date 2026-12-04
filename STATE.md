# PROJECT APEX — MASTER STATE FILE

Read this first in every new session. Update it at the end of every session.

**Last updated:** 2026-12-04 (E018 earnings drift: not supported; see docs/CONTINUATION.md)
**Phase:** 1 (infrastructure built; first experiment round complete and recorded)
**Live trading:** none. Paper trading: none yet. No money has been spent.

## What exists and works
- Data layer with immutable, hashed vintages and a provenance manifest (`apex/data/acquire.py`).
- Point-in-time feature builder for the Shiller S&P composite, 1871–2023 (`apex/data/shiller.py`),
  with publication lags and a truncation test proving no feature uses future data.
- Monthly index-vs-cash backtester with execution lag and era-based costs (`apex/backtest.py`).
- Validation toolkit: PSR, Deflated Sharpe, stationary block bootstrap, Newey-West, OOS R², Clark-West.
- Hash-chained, append-only registries (`registry/*.jsonl`) and a one-time holdout guard.
- Pre-registration files (`prereg/`) committed to git before any experiment ran.
- 4 integrity tests passing (`python3 -m pytest -q tests/`).

## Results so far (holdout = 1990-01 to 2023-06, evaluated once)
| ID | Question | Verdict | Key numbers |
|---|---|---|---|
| E000 | Do monthly-average prices fake trend profits? | SUPPORTED | Pure random walk: naive Sharpe 0.31, corrected 0.00. All later tests use a 1-month skip. |
| E001 | 10-month SMA timing beats buy-and-hold? | MIXED | Holdout Sharpe 0.95 vs 0.84, CI on diff [-0.31, +0.57] (not significant). Max drawdown -19% vs -49%. CAGR 8.4% vs 10.0%. |
| E002 | 12-month time-series momentum beats buy-and-hold? | MIXED | Holdout similar to E001. Post-publication (2012–2023) Sharpe significantly WORSE than buy-and-hold (diff -0.30, CI [-0.55, -0.03]). |
| E003 | Point-in-time CAPE forecasts 10-yr real returns OOS? | NOT SUPPORTED | OOS R² +0.36 in 1950–89, then -0.18 in 1990–2013. Only ~2–4 independent observations per window. |
| E004a | Logistic model predicts next-month direction? | NOT SUPPORTED | Brier skill vs base rate: -0.06 (validation), -0.01 (holdout). Worse than "always predict the base rate." |
| E004b | Gradient boosting, same task | NOT SUPPORTED | Brier skill -0.09 (validation), -0.13 (holdout), both CIs below 0. AUC 0.45 in holdout. Trading version significantly worse than buy-and-hold. Holdout run resumed with user approval after an interruption. |
| E009 | Does the live month-end-close rule behave like the tested E001 rule? (SPY 2000-2026, Bigdata.com) | PASS | Live: Sharpe 0.83, max drawdown -23%, CAGR 7.9% (cash 0) to 9.0% (cash at 10y yield). Buy-and-hold: Sharpe 0.64, max drawdown -51%, CAGR 8.7%. Live vs tested construction: Sharpe diff +0.04 [-0.22, +0.25]. |
| E010 | Whipsaw buffers (1% band, 2% band, half-step) | ADOPT 2% band (rule v2, effective Dec 31, 2026) | Mechanical pre-registered choice: fewest switches among variants that cut switching 30%+ without losing more than 0.05 Sharpe. 2% band: 0.73 switches/yr vs 1.5, Sharpe 0.84. Note: the 1% band had a higher Sharpe (1.01) but the pre-registered rule picks fewest switches; choosing it now would be post-hoc. |
| A7 | Forecast baseline from month-end closes | UPDATED | Up-month rate 60.7% (SPY 2000-02 to 2026-10, n=321) replaces 57.4% from the Dec 31, 2026 forecast on. |
| E011 | Weekly sector rotation, 6 price signals (9 SPDR sector ETFs, 2000-2019) | NOT SUPPORTED (validation) | No signal survived Holm; 4-week momentum significantly negative in both periods. |
| E012 | 4-week sector bounce-back (buy last month's 3 worst sectors) | NOT SUPPORTED (holdout, owner-approved) | 2020-2026: -3.4%/yr vs equal-weight; +81% cumulative vs +139% equal-weight and +148% SPY. |
| E013 | Sector news sentiment, weekly (Bigdata.com) | NOT SUPPORTED (validation) | Tone signal flipped sign: -9.5%/yr 2006-14, +3.1%/yr 2015-19. |
| E014 | Stocks funds are piling into (13F holder count change), quarterly | NOT SUPPORTED (validation) | +2.6%/yr 2014-18 (t 2.5) then +0.2%/yr 2019-21. Survivorship-biased universe. |
| E015a | Insider buying (officers/directors, $25k+, by filing date), quarterly | NOT SUPPORTED (validation) | +2.4%/yr 2010-16 (t 1.5, not significant) then 0.0%/yr 2017-20. 170-stock universe (budget). Holdout not spent. |
| E015b | Congressional (House) buying | NOT RUN | $20 budget bought only 2014 House data; finishing would cost ~$25 more. Pre-registration stands. |
| E016 | Multi-asset momentum (top 3 of stocks, intl, EM, REITs, gold, commodities, bonds; monthly) | NOT SUPPORTED (validation) | Sharpe 0.27 vs SPY 0.92 in 2014-19 (p 0.99 the wrong way); 3.3%/yr vs 11.9%. Cut 2008 drawdown to -23% vs -51% but lagged badly after. Holdout not spent. |
| E017 | Bounded symbolic search (4,096 formulas), monthly S&P excess return t+2 (branch phase2) | PASSED VALIDATION, then NOT SUPPORTED (holdout E017H) | Validation 1950-89: search-adjusted p 0.010. Holdout 1990-2023 (one-time, approved): out-of-sample R² -0.6%, Clark-West p 0.54; long/cash rule 9.8%/yr vs 10.2% buy-and-hold. Family closed. |
| E018 | Earnings surprise drift: long top-quintile surprise, short bottom quintile, S&P 500, monthly (branch phase2) | NOT SUPPORTED (validation) | Before costs +0.17%/month in 2013-19 (+0.25% in 2001-12); after 40 bps monthly trading costs -0.23%/month (t -1.04). Long-only top quintile trailed the index. Holdout not spent. |
| Z | Deflated Sharpe audit across all trials | DONE | 8 trials counted. All strategies clear Sharpe > 0 (trivial in a rising market). Probability of beating buy-and-hold's Sharpe: SMA10 0.70, TSMOM 0.73, logit 0.32, GBM 0.15. None near the 0.95 bar. |
| E005a/b | Volatility-managed exposure (6m vol, monthly data) | NOT SUPPORTED (validation) | Sharpe significantly below buy-and-hold in 1950-89 (no leverage: -0.10; 1.5x: -0.18). Monthly-average data is too crude for this idea; a proper test needs daily prices. Holdout not spent. |
| E006 | Pattern discovery engine v1: 95 historical patterns, false-discovery control | 2 REPLICATED (holdout, owner-approved) | Of 5 validation survivors, holdout 1990-2023 confirmed: high CAPE -> lower next-12m returns (t -2.67) and high dividend yield -> higher next-12m returns (t +2.82). Interest-rate patterns FAILED (t about 0). Earnings yield missed after correction. Caveat: this confirms the relationship within each era; it is not yet a tested out-of-sample forecast (E003 showed CAPE failing OOS at 10 years). |
| E007a/b | Historical analog engine (20 nearest past states) | NOT SUPPORTED (validation) | OOS R² -0.05 at both 1m and 12m horizons; trading version significantly worse than buy-and-hold. Holdout not spent. |
| E008 | Valuation (CAPE + dividend yield) as a real 12m forecast and 100/50 allocation rule | NOT SUPPORTED (holdout, owner-approved) | Forecast worked 1950-89 (OOS R² +0.09) then failed 1990-2022 (OOS R² -0.18). Markets stayed 'expensive' vs history for the entire holdout, so the rule sat at 50% equity 100% of the time: CAGR 5.2% vs 10.0%. Lesson: a real relationship (E006) can still be useless for timing. |

**Honest bottom line:** nothing tested so far beats buy-and-hold on risk-adjusted return with
statistical confidence. Trend rules reliably cut drawdowns at the cost of return. That is the
baseline every future model must clear.

## Next actions (in order)
1. DIRECTION (owner decision 2026-11-30): Apex is for personal investing, so it uses only data licensed for that use. WRDS dropped; no WRDS data in the project.
2. Owner wants a tool that says what/when to invest (daily/weekly) and weighs current events. Plan: weekly briefing + daily risk alerts; every call logged in the prediction ledger and scored; news treated as untested context until it earns a track record.
2b. Personal decision engine: index-fund core + risk overlay from signals that pass gates + monthly recommendation + forecast scorecard.
3. News/event patterns: build a dated event database; use Bigdata.com for news history where coverage allows.
4. Daily price data (needed for a proper volatility-managed test and any short-horizon work).
5. Get Shiller's current `ie_data.xls` (user to download from his Yale page) → extend fundamentals past 2023-06.
6. Start the prospective prediction ledger (`registry/predictions.jsonl`): climatology baseline + any model that passes.
7. Add cash/T-bill series (FRED TB3MS) to replace the cash-return bounds.
8. Phase 2 data: survivorship-free stock-level data (WRDS via Ole Miss if available).

## Known limitations / open data issues
- Rows after 2023-06 in the Shiller mirror are FRED prices of unverified monthly construction; flagged, not used.
- Validation-stage results are recorded with APEX_RECORD=1 (no holdout touched); experiments that fail validation never spend the holdout.
- Transaction-cost schedule is an unverified assumption (see `apex/config.py`).
- No true T-bill series before 1953 in hand; cash return reported as bounds.
- The LLM building this already knows historical outcomes; pre-registration and the holdout guard
  limit, but cannot remove, that contamination. Only forward predictions are fully clean.

## Environment notes
- Cloud build environment reaches only GitHub and PyPI; most data sites are blocked from the shell.
- Connectors available: Financial Datasets (account balance $0; requests fail until funded, do not
  fund without user approval), Bigdata.com (news/sentiment).
- Project mirror on user's Mac: `~/Desktop/Project Apex/`.

## Live system (started 2026-11-30)
- Model portfolio: E001 10-month trend rule on SPY, month-end-close version; S&P 500 index fund vs money market fund. Paper only.
- Live log (stance, month-end decisions, predictions, scores, weekly briefings): Claude Doc "Project Apex: Live Log", https://claude.ai/artifact/FwhvJDFRCegK8HYmincN8V
- Scheduled tasks (cloud, auto-approved, push notifications): "Apex daily check" weekdays 4:45pm CT (trig_016xJz8417fak1bsC4RyHu7B); "Apex weekly briefing" Sundays 6:41pm CT (trig_01RHHmsdBZbNPB45zHcTXWyR). Data: Bigdata.com SPY (rp id 672082), VIX GitHub mirror, news via Bigdata.com search.
- Local tool: scripts/live_signal.py (stdlib only) + data/live/spy_daily.csv; registry/constants.json holds the 57.4% up-month base rate. When the Mac is connected, mirror the doc's month-end decisions and predictions into registry/model_portfolio.jsonl and registry/predictions.jsonl.
- Data note: Shiller mirror updated 2026-11-30; fundamentals now run to 2026-11 (recent months partly estimates).
- 2026-11-30 month-end decision (rule v1): SPY 731.88 vs 10-month average 732.25 (-0.05%) -> SAFE for December. Logged in registry/model_portfolio.jsonl.
- Rule v2 (2% band) effective with the Dec 31, 2026 decision; implemented in scripts/live_signal.py and stated in the Live Log.
- Audit A-list status (2026-11-30): A1 done (E009), A2 done (E010), A5/A6/A8 done (scheduled task prompts updated), A7 done. A3/A4 done 2026-12-02: code and ledgers live in the private repo github.com/rhbarranco/project-apex (branch main). The daily check clones it, runs tests and chain checks, computes the stance with scripts/live_signal.py, appends SPY closes, logs to the ledger and pushes; the weekly briefing clones read-only and audits the daily commits.
- Sync note: parts of this STATE were written while the Mac was offline; sync at the next session.


## Phase II (branch `phase2`)
- Brief: docs/briefs/2026-12-02_Phase2_Master_Instructions.pdf. Audit: docs/PHASE2_AUDIT.md.
- Done: package verified (13 tests isolated), grammar + RTDSM adapter integrated, durable queue, E017 batch. Earlier: component inventory; registry/sources.json (statuses tested 2026-12-03); apex/pit.py fact contract and as-of join with leakage/poisoning tests (16 tests pass).
- Blocked: companion ZIP not received; SEC/FRED/Philadelphia Fed/GDELT unreachable from both shells.
- Defect: 2026-12-02 daily check updated the Live Log but pushed no commit; prompt fixed 2026-12-03, verify next run.
