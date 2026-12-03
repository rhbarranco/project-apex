import hashlib
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from apex import pit  # noqa: E402
from apex.data import rtdsm  # noqa: E402
from apex.discovery import UPSTREAM_SHA256  # noqa: E402
from apex.discovery.data_upstream import asof_observations  # noqa: E402
from apex.discovery.expressions import Expr, generate  # noqa: E402
from apex.discovery.validation import purged_fold, search  # noqa: E402


def test_upstream_files_unmodified():
    for name, h in UPSTREAM_SHA256.items():
        assert hashlib.sha256((ROOT / "apex/discovery" / name).read_bytes()).hexdigest() == h


@pytest.fixture(scope="module")
def facts():
    return rtdsm.facts()


def test_rtdsm_facts_satisfy_contract(facts):
    f = pit.validate(facts)
    assert len(f) > 100_000 and f.vintage_id.nunique() > 700


@pytest.mark.parametrize("d", ["1970-02-01", "1980-06-01", "1989-12-01"])
def test_pit_asof_matches_upstream_reader(facts, d):
    ours = pit.asof(facts, d).set_index("observation_period").value.sort_index()
    theirs = asof_observations(facts, pd.Timestamp(d, tz="UTC")).set_index("observation_period").value.sort_index()
    pd.testing.assert_series_equal(ours, theirs, check_names=False)


def test_vintage_poisoning_cannot_reach_earlier_decisions(facts):
    d = "1980-06-01"
    poisoned = facts.copy()
    later = pd.to_datetime(poisoned.available_at, utc=True) > pd.Timestamp(d, tz="UTC")
    poisoned.loc[later, "value"] = -1.0
    pd.testing.assert_frame_equal(pit.asof(facts, d), pit.asof(poisoned, d))


def test_growth_uses_one_vintage(facts):
    vid = facts.vintage_id.iloc[-1]
    g = rtdsm.growth_in_vintage(facts, vid)
    assert np.isfinite(g.dropna()).all() and g.dropna().abs().max() < 0.5


def test_purged_fold_rejects_duplicates_with_writable_copy():
    # Upstream test mutates a read-only pandas 3 array; same check with an explicit copy.
    d = pd.date_range("2000-01-01", periods=100).to_numpy().copy()
    d[20] = d[19]
    with pytest.raises(ValueError):
        purged_fold(d, d, "2000-03-01", "2000-04-01")


def test_search_is_blind_to_future_rows():
    rng = np.random.default_rng(9)
    X, y = rng.normal(size=(200, 3)), rng.normal(size=200)
    expr = generate(3, 40, 1)
    folds = [(np.arange(80), np.arange(85, 120))]
    a = search(X, y, expr, folds)
    X[120:], y[120:] = 1e10, 1e10
    np.testing.assert_array_equal(a["objective"], search(X, y, expr, folds)["objective"])
    assert Expr.from_json(expr[5].json()) == expr[5]
