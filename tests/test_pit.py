import json
import sys
from pathlib import Path

import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from apex import pit  # noqa: E402


def facts():
    base = dict(entity_id="US", feature="real_gdp", units="bn_2017usd", availability_basis="conservative_convention",
                source_record_id="x", source_sha256="0" * 64, parser_version="t1")
    rows = [
        # Q1 first release, then a revision a month later
        dict(observation_period="2020Q1", period_end="2020-03-31", value=100.0, vintage_id="v2020-04",
             available_at="2020-05-01"),
        dict(observation_period="2020Q1", period_end="2020-03-31", value=97.0, vintage_id="v2020-05",
             available_at="2020-06-01"),
        dict(observation_period="2020Q2", period_end="2020-06-30", value=90.0, vintage_id="v2020-07",
             available_at="2020-08-01"),
    ]
    return pd.DataFrame([{**base, **r} for r in rows])


def test_asof_uses_only_vintages_known_then():
    a = pit.asof(facts(), "2020-05-15")
    assert list(a.value) == [100.0]           # revision not yet known
    a = pit.asof(facts(), "2020-06-15")
    assert list(a.value) == [97.0]            # revision replaces first print


def test_future_value_poisoning_cannot_leak():
    f = facts()
    poisoned = f.copy()
    poisoned.loc[poisoned.vintage_id == "v2020-07", "value"] = 1e9  # change a future-only value
    for t in ["2020-05-15", "2020-06-15", "2020-07-31"]:
        pd.testing.assert_frame_equal(pit.asof(f, t), pit.asof(poisoned, t))


def test_latest_period_respects_availability():
    assert pit.latest_period_value(facts(), "2020-07-31", "real_gdp", "US") == ("2020Q1", 97.0)
    assert pit.latest_period_value(facts(), "2020-08-01", "real_gdp", "US") == ("2020Q2", 90.0)


def test_unknown_availability_refused():
    f = facts()
    f.loc[0, "available_at"] = None
    with pytest.raises(pit.PITError):
        pit.validate(f)


def test_available_before_period_end_refused():
    f = facts()
    f.loc[2, "available_at"] = "2020-06-01"
    with pytest.raises(pit.PITError):
        pit.validate(f)


def test_operational_mode_waits_for_retrieval():
    f = facts().assign(retrieved_at="2020-06-20")
    assert pit.asof(f, "2020-06-15", mode="operational").empty
    assert list(pit.asof(f, "2020-06-21", mode="operational").value) == [97.0]


def test_source_registry_schema():
    reg = json.loads((ROOT / "registry/sources.json").read_text())
    vocab = set(reg["status_vocabulary"])
    ids = [s["id"] for s in reg["sources"]]
    assert len(ids) == len(set(ids))
    for s in reg["sources"]:
        assert s["status"] in vocab, s["id"]
        for k in ("name", "url", "access", "status", "last_verified", "claim_source"):
            assert k in s, (s["id"], k)
        if s["status"] == "operational":
            assert s.get("last_success"), s["id"]
