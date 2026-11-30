"""Central configuration. Every experiment imports splits and cost assumptions from here
so that no experiment can quietly use a different split or a cheaper cost model."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA_RAW = ROOT / "data" / "raw"
DATA_PROCESSED = ROOT / "data" / "processed"
REGISTRY = ROOT / "registry"
REPORTS = ROOT / "reports"
PREREG = ROOT / "prereg"

# ---------------------------------------------------------------------------
# Data partitions (monthly). Fixed before any experiment was run. Do not edit
# without logging a methodology change in registry/methodology_changes.jsonl.
#   train       : exploration, parameter choice, model fitting
#   validation  : model selection; may be viewed repeatedly (counts as trials)
#   holdout     : evaluated ONCE per pre-registered hypothesis (see ledger.holdout_guard)
# Holdout ends 2023-06 because dividends/earnings/CPI in the Shiller vintage end there;
# total-return backtests are impossible after that without a new data vintage.
# ---------------------------------------------------------------------------
SPLITS = {
    "train": ("1871-01-01", "1949-12-01"),
    "validation": ("1950-01-01", "1989-12-01"),
    "holdout": ("1990-01-01", "2023-06-01"),
}

# ---------------------------------------------------------------------------
# Point-in-time publication lags (months). Conservative by design.
# Shiller earnings/dividends before 1926 are interpolated from ANNUAL data, so a
# monthly value can embed information from later in the year -> 15-month lag.
# From 1926 they are interpolated from quarterly S&P figures -> 6-month lag.
# CPI: 1-month lag (pre-1913 is the annual Warren-Pearson index -> 12 months).
# ---------------------------------------------------------------------------
EARNINGS_LAG_PRE1926 = 15
EARNINGS_LAG_POST1926 = 6
CPI_LAG_PRE1913 = 12
CPI_LAG_POST1913 = 1

# Shiller prices are MONTHLY AVERAGES of daily closes. A signal formed from month t's
# average and traded into month t+1's return leaks information (Working, 1960).
# Default: skip one month between signal and the return it earns. See E000.
DEFAULT_EXECUTION_SKIP = 1

# ---------------------------------------------------------------------------
# One-way transaction cost assumptions for trading the broad index, in basis points.
# ASSUMPTION, NOT VERIFIED: era-based, deliberately conservative. Source to check:
# Jones, C. M. (2002), "A Century of Stock Market Liquidity and Trading Costs".
# ---------------------------------------------------------------------------
COST_SCHEDULE_BPS = [
    ("1871-01-01", 100.0),
    ("1975-05-01", 25.0),   # post fixed-commission deregulation
    ("2001-04-01", 5.0),    # post decimalization; index ETFs/futures available
]

ANNUALIZATION = 12
