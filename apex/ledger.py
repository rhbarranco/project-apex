"""Append-only, hash-chained registries.

Every record stores the SHA-256 of the previous record. Editing or deleting any past
line breaks the chain, which verify_chain() detects. Commit the registry to git (and
push to a remote) to get an external timestamp the system itself cannot rewrite.
"""
from __future__ import annotations

import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

from .config import REGISTRY

GENESIS = "0" * 64


def _canon(obj) -> str:
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), default=str)


def _read(path: Path) -> list[dict]:
    if not path.exists():
        return []
    return [json.loads(l) for l in path.read_text().splitlines() if l.strip()]


def append(name: str, record: dict) -> dict:
    path = REGISTRY / f"{name}.jsonl"
    rows = _read(path)
    prev = rows[-1]["hash"] if rows else GENESIS
    body = dict(record)
    body["recorded_at_utc"] = datetime.now(timezone.utc).isoformat()
    body["seq"] = len(rows)
    body["prev_hash"] = prev
    body["hash"] = hashlib.sha256(_canon(body).encode()).hexdigest()
    with path.open("a") as f:
        f.write(_canon(body) + "\n")
    return body


def verify_chain(name: str) -> tuple[bool, str]:
    rows = _read(REGISTRY / f"{name}.jsonl")
    prev = GENESIS
    for i, r in enumerate(rows):
        h = r.pop("hash")
        if r["prev_hash"] != prev:
            return False, f"{name}: broken link at seq {i}"
        if hashlib.sha256(_canon(r).encode()).hexdigest() != h:
            return False, f"{name}: record {i} was modified"
        prev = h
    return True, f"{name}: {len(rows)} records, chain intact"


def read(name: str) -> list[dict]:
    return _read(REGISTRY / f"{name}.jsonl")


class HoldoutAlreadyUsed(RuntimeError):
    pass


def holdout_guard(experiment_id: str, prereg_file: str, reason: str = "") -> None:
    """Permit exactly one holdout evaluation per pre-registered experiment.

    A second access requires an explicit reason and is logged as such, so any
    re-use of the holdout is visible in the permanent record."""
    prior = [r for r in read("holdout_access") if r["experiment_id"] == experiment_id]
    if prior and not reason:
        raise HoldoutAlreadyUsed(
            f"{experiment_id} already touched the holdout at {prior[0]['recorded_at_utc']}. "
            "Pass a reason to override; the override is permanently logged."
        )
    append("holdout_access", {
        "experiment_id": experiment_id,
        "prereg_file": prereg_file,
        "access_number": len(prior) + 1,
        "override_reason": reason or None,
    })
