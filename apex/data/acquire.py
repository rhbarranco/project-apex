"""Data acquisition with provenance.

Every download is stored as an immutable vintage (never overwritten), hashed, and logged
to registry/data_manifest.jsonl. Experiments record the hashes they used, so any result
can be traced to the exact bytes it was computed from.
"""
from __future__ import annotations

import hashlib
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

from .. import ledger
from ..config import DATA_RAW

GH = "https://raw.githubusercontent.com/datasets"

# Sources reachable from the current build environment (GitHub mirrors only).
SOURCES = {
    "shiller_sp500_monthly": {
        "url": f"{GH}/s-and-p-500/main/data/data.csv",
        "description": "Shiller monthly S&P composite: price (monthly avg of daily closes), "
                       "dividends, earnings, CPI, long rate, CAPE. 1871-present; fundamentals end 2023-06.",
        "original_source": "Robert Shiller, Yale (econ.yale.edu/~shiller/data.htm); FRED SP500 after 2023-06",
        "license": "Mirror maintainer: ODC-PDDL. Credit Shiller.",
    },
    "us_10y_yield_monthly": {
        "url": f"{GH}/bond-yields-us-10y/main/data/monthly.csv",
        "description": "US 10-year Treasury constant maturity yield, monthly, 1953-present.",
        "original_source": "FRED (Federal Reserve H.15)",
        "license": "Public domain (US government data)",
    },
    "cpi_us_monthly": {
        "url": f"{GH}/cpi-us/main/data/cpiai.csv",
        "description": "US CPI-U all items, monthly, 1913-present.",
        "original_source": "BLS",
        "license": "Public domain (US government data)",
    },
    "vix_daily": {
        "url": f"{GH}/finance-vix/main/data/vix-daily.csv",
        "description": "CBOE VIX daily OHLC, 1990-present.",
        "original_source": "CBOE",
        "license": "CBOE terms; mirror redistributes. Verify before commercial use.",
    },
    "sp500_constituents_current": {
        "url": f"{GH}/s-and-p-500-companies/main/data/constituents.csv",
        "description": "CURRENT S&P 500 constituents only. Survivorship-biased; never use for historical backtests.",
        "original_source": "Wikipedia-derived",
        "license": "ODC-PDDL (mirror)",
    },
}


def fetch(source_id: str, timeout: int = 30) -> Path:
    src = SOURCES[source_id]
    with urllib.request.urlopen(src["url"], timeout=timeout) as r:
        payload = r.read()
    sha = hashlib.sha256(payload).hexdigest()
    folder = DATA_RAW / source_id
    folder.mkdir(parents=True, exist_ok=True)
    existing = [p for p in folder.glob("*.csv") if p.stem.endswith(sha[:12])]
    if existing:
        return existing[0]  # identical vintage already stored
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    path = folder / f"{stamp}_{sha[:12]}.csv"
    path.write_bytes(payload)
    ledger.append("data_manifest", {
        "source_id": source_id,
        "url": src["url"],
        "original_source": src["original_source"],
        "sha256": sha,
        "bytes": len(payload),
        "stored_as": str(path.relative_to(DATA_RAW.parent.parent)),
    })
    return path


def latest(source_id: str) -> Path:
    files = sorted((DATA_RAW / source_id).glob("*.csv"))
    if not files:
        raise FileNotFoundError(f"No vintage for {source_id}; run scripts/fetch_all.py")
    return files[-1]


def sha256_of(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()
