"""Integrity tests. Run: python3 -m pytest -q tests/"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from apex import backtest, ledger  # noqa: E402
from apex.data import shiller  # noqa: E402

FEATURES = None


def _features(panel):
    return panel[[c for c in panel.columns if c.startswith("f_")]]


def test_features_have_no_lookahead():
    """Truncating the raw data at date T must not change any feature at or before T.
    If a feature used future rows, truncation would change it."""
    raw = shiller.load_raw()
    full = _features(shiller.build_panel(raw))
    for T in ["1900-06-01", "1926-12-01", "1950-03-01", "1987-10-01", "2008-09-01", "2023-06-01"]:
        trunc = _features(shiller.build_panel(raw.loc[:T].copy()))
        a = full.loc[:T]
        pd.testing.assert_frame_equal(a, trunc, check_freq=False)


def test_zeros_are_missing_not_data():
    raw = shiller.load_raw()
    assert raw.loc["2024-01-01", "earn"] != 0
    assert np.isnan(raw.loc["2024-01-01", "earn"])


def test_backtest_timing_skip():
    idx = pd.date_range("2000-01-01", periods=6, freq="MS")
    w = pd.Series([0, 1, 0, 0, 0, 0], index=idx, dtype=float)
    r = pd.Series([0.1] * 6, index=idx)
    c = pd.Series([0.0] * 6, index=idx)
    out = backtest.run(w, r, c, skip=1, cost_multiplier=0)
    # Decision at end of Feb (index 1) -> held in April (index 3) only.
    assert out.loc["2000-04-01", "w"] == 1.0
    assert out.loc["2000-03-01", "w"] == 0.0
    assert out.loc["2000-05-01", "w"] == 0.0


def test_ledger_detects_tampering(tmp_path, monkeypatch):
    monkeypatch.setattr(ledger, "REGISTRY", tmp_path)
    ledger.append("t", {"x": 1})
    ledger.append("t", {"x": 2})
    assert ledger.verify_chain("t")[0]
    p = tmp_path / "t.jsonl"
    p.write_text(p.read_text().replace('"x":1', '"x":9'))
    assert not ledger.verify_chain("t")[0]
