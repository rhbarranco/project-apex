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


def test_pattern_library_has_no_lookahead():
    from apex import patterns
    raw = shiller.load_raw()
    full_P = shiller.build_panel(raw)
    full = pd.concat([patterns.market_signals(full_P), patterns.analog_state(full_P)], axis=1)
    for T in ["1926-12-01", "1987-10-01", "2008-09-01"]:
        P = shiller.build_panel(raw.loc[:T].copy())
        trunc = pd.concat([patterns.market_signals(P), patterns.analog_state(P)], axis=1)
        pd.testing.assert_frame_equal(full.loc[:T], trunc, check_freq=False)


def test_leverage_financing():
    idx = pd.date_range("2000-01-01", periods=4, freq="MS")
    out = backtest.run(pd.Series(1.5, index=idx), pd.Series(0.01, index=idx),
                       pd.Series(0.0, index=idx), skip=0, cost_multiplier=0,
                       max_weight=1.5, borrow_spread_annual=0.12)
    # 1.5 x 1% asset return minus 0.5 x (0% + 1%/month spread) = 1.0%
    assert abs(out["gross"].iloc[-1] - 0.010) < 1e-12


def test_zeros_are_missing_not_data():
    """Vintage-agnostic: no fundamental column may contain a literal 0 after loading."""
    raw = shiller.load_raw()
    for col in ["div", "earn", "cpi", "long_rate", "cape_shiller"]:
        assert not (raw[col] == 0).any(), col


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
