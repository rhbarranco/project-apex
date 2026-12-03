"""Point-in-time fact contract and as-of joins (Phase II, Milestone 2).

A fact is one value of one feature for one entity and observation period, as published in one
vintage. Revisions are new rows (new vintage_id, later available_at); nothing is overwritten.

Modes (declare one per experiment):
  historical  : usable at available_at (a documented historical availability time)
  operational : usable at max(available_at, retrieved_at) + processing_delay
Unknown availability is an error, never a silent period-end default.
"""
from __future__ import annotations

import pandas as pd

FACT_COLUMNS = [
    "entity_id", "feature", "observation_period", "value", "units", "period_end",
    "vintage_id", "available_at", "availability_basis", "source_record_id",
    "source_sha256", "parser_version",
]
OPTIONAL_COLUMNS = ["retrieved_at", "security_id", "mapping_available_at", "dimensions"]
AVAILABILITY_BASES = {"documented_release_time", "conservative_convention", "filing_acceptance",
                      "retrieval_time"}


class PITError(ValueError):
    pass


def validate(facts: pd.DataFrame) -> pd.DataFrame:
    missing = [c for c in FACT_COLUMNS if c not in facts.columns]
    if missing:
        raise PITError(f"missing fact columns: {missing}")
    f = facts.copy()
    for c in ("available_at", "period_end") + (("retrieved_at",) if "retrieved_at" in f else ()):
        f[c] = pd.to_datetime(f[c], utc=True)
    if f.available_at.isna().any():
        raise PITError("unknown available_at: refuse rather than default to period end")
    bad = set(f.availability_basis) - AVAILABILITY_BASES
    if bad:
        raise PITError(f"unknown availability_basis: {bad}")
    if (f.available_at < f.period_end).any():
        raise PITError("a fact is available before its observation period ends")
    key = ["entity_id", "feature", "observation_period", "vintage_id"]
    if f.duplicated(key).any():
        raise PITError("duplicate (entity, feature, period, vintage) rows")
    return f


def usable_at(f: pd.DataFrame, mode: str, processing_delay: str = "0h") -> pd.Series:
    if mode == "historical":
        return f.available_at
    if mode == "operational":
        if "retrieved_at" not in f:
            raise PITError("operational mode needs retrieved_at")
        return f[["available_at", "retrieved_at"]].max(axis=1) + pd.Timedelta(processing_delay)
    raise PITError(f"unknown mode {mode!r}")


def asof(facts: pd.DataFrame, decision_time, mode: str = "historical",
         processing_delay: str = "0h") -> pd.DataFrame:
    """Latest vintage of each (entity, feature, observation_period) usable at decision_time."""
    f = validate(facts)
    t = pd.Timestamp(decision_time)
    t = t.tz_localize("UTC") if t.tzinfo is None else t.tz_convert("UTC")
    f = f.assign(_usable=usable_at(f, mode, processing_delay))
    f = f[f._usable <= t]
    if f.empty:
        return f.drop(columns="_usable")
    f = f.sort_values("_usable").groupby(["entity_id", "feature", "observation_period"],
                                         as_index=False).tail(1)
    return f.drop(columns="_usable").reset_index(drop=True)


def latest_period_value(facts: pd.DataFrame, decision_time, feature: str, entity_id: str,
                        **kw) -> tuple[str, float] | None:
    """Most recent observation period known at decision_time, with its as-of value."""
    a = asof(facts, decision_time, **kw)
    a = a[(a.feature == feature) & (a.entity_id == entity_id)]
    if a.empty:
        return None
    row = a.sort_values("period_end").iloc[-1]
    return row.observation_period, float(row.value)
