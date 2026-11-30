"""Tests for the live signal engine (stdlib script)."""
import importlib.util
import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("live_signal", ROOT / "scripts" / "live_signal.py")
ls = importlib.util.module_from_spec(spec); sys.path.insert(0, str(ROOT)); spec.loader.exec_module(ls)


def test_band_state_machine():
    S, F = ls.STOCKS, ls.SAFE
    assert ls.stance_v2(99.0, 100.0, S) == S     # 1% below: inside band, stay
    assert ls.stance_v2(97.9, 100.0, S) == F     # >2% below: exit
    assert ls.stance_v2(101.5, 100.0, F) == F    # inside band: stay out
    assert ls.stance_v2(102.1, 100.0, F) == S    # >2% above: re-enter


def test_month_ends_and_threshold(tmp_path, monkeypatch):
    rows = [(date(2026, m, 28), 100.0 + m) for m in range(1, 11)]
    me = ls.month_ends(rows)
    assert len(me) == 10 and me[-1][1] == 110.0
    s = ls.signal(rows)
    assert abs(s["sma10_month_end"] - 105.5) < 1e-9
    assert s["trend_stance_if_month_ended_now"] == ls.STOCKS


def test_month_end_session_detection():
    assert ls.is_month_complete(date(2026, 11, 30), [])      # Monday Nov 30 -> next weekday is Dec 1
    assert not ls.is_month_complete(date(2026, 11, 27), [])  # Friday Nov 27 -> Mon Nov 30 same month
