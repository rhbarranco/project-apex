"""Shared helpers for experiments.

Holdout discipline: holdout metrics are computed only when the environment variable
APEX_HOLDOUT=1 is set, and only after ledger.holdout_guard() logs the access. Debug runs
therefore never see holdout numbers.
"""
from __future__ import annotations

import hashlib
import json
import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from apex import backtest, ledger, stats  # noqa: E402
from apex.config import PREREG, REPORTS, SPLITS  # noqa: E402
from apex.data import shiller  # noqa: E402
from apex.data.acquire import latest, sha256_of  # noqa: E402

HOLDOUT_ON = os.environ.get("APEX_HOLDOUT") == "1"
# Official record of a validation-stage result (no holdout touched). Used to permanently log
# experiments that fail before the holdout, and stage-1/2 results of multi-stage experiments.
RECORD_VALIDATION = os.environ.get("APEX_RECORD") == "1"


def file_sha(p: Path) -> str:
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def panel() -> pd.DataFrame:
    return shiller.build_panel()


def data_hashes() -> dict:
    return {"shiller_sp500_monthly": sha256_of(latest("shiller_sp500_monthly"))}


def periods(include_holdout: bool) -> dict:
    p = {"train": SPLITS["train"], "validation": SPLITS["validation"]}
    if include_holdout:
        p["holdout"] = SPLITS["holdout"]
    return p


def record(experiment_id: str, title: str, prereg: str, code_file: str, params: dict,
           results: dict, verdict: str, notes: str = "") -> dict:
    rec = {
        "experiment_id": experiment_id,
        "title": title,
        "prereg_file": prereg,
        "prereg_sha256": file_sha(PREREG / prereg),
        "code_file": code_file,
        "code_sha256": file_sha(ROOT / code_file),
        "data_sha256": data_hashes(),
        "holdout_evaluated": HOLDOUT_ON,
        "stage": "holdout" if HOLDOUT_ON else "validation",
        "params": params,
        "results": results,
        "verdict": verdict,
        "notes": notes,
    }
    if HOLDOUT_ON or RECORD_VALIDATION:
        ledger.append("experiments", rec)
    else:
        print("[debug run: not recorded to permanent registry]")
    return rec


def write_report(name: str, text: str) -> Path:
    REPORTS.mkdir(exist_ok=True)
    suffix = "" if HOLDOUT_ON else ("_validation_stage" if RECORD_VALIDATION else "_DEBUG_no_holdout")
    p = REPORTS / f"{name}{suffix}.md"
    p.write_text(text)
    return p


def fmt_perf_table(rows: dict[str, dict]) -> str:
    cols = ["start", "end", "cagr", "vol_ann", "sharpe_ann", "sortino_ann", "max_drawdown"]
    head = "| strategy | " + " | ".join(cols) + " |\n|" + "---|" * (len(cols) + 1) + "\n"
    body = ""
    for k, v in rows.items():
        cells = []
        for c in cols:
            x = v.get(c)
            cells.append(f"{x:.3f}" if isinstance(x, float) else str(x))
        body += f"| {k} | " + " | ".join(cells) + " |\n"
    return head + body


def jsonable(o):
    return json.loads(json.dumps(o, default=lambda x: float(x) if isinstance(x, (np.floating,)) else str(x)))
