"""Durable experiment queue: specs, states, budgets, atomic checkpoints, safe resume.

A job is a JSON spec in queue/jobs/<job_id>.json. Its work is split into ordered steps; each
finished step writes queue/checkpoints/<job_id>/<step>.json atomically (tmp file + os.replace).
A resumed job skips steps whose checkpoint exists, so completed work is never redone or duplicated.
Every attempt (success, interruption, failure, budget stop) is appended to queue/attempts.jsonl.
A lock file prevents two workers running the same job. No network, no model calls.

States: queued, running, checkpointed, completed, interrupted, failed, canceled.
"""
from __future__ import annotations

import json
import os
import time
import traceback
from datetime import datetime, timezone
from pathlib import Path
from typing import Callable

ROOT = Path(__file__).resolve().parents[1]
STATES = {"queued", "running", "checkpointed", "completed", "interrupted", "failed", "canceled"}
REQUIRED = {"job_id", "kind", "hypothesis_family", "prereg", "priority", "seed", "budget", "steps"}
RUNNERS: dict[str, Callable] = {}


class BudgetExceeded(RuntimeError):
    pass


def now() -> str:
    return datetime.now(timezone.utc).isoformat()


def _atomic_write(path: Path, obj) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + f".tmp{os.getpid()}")
    tmp.write_text(json.dumps(obj, indent=1, sort_keys=True, default=str))
    with open(tmp, "rb+") as fh:
        os.fsync(fh.fileno())
    os.replace(tmp, path)


class Queue:
    def __init__(self, root: Path | None = None):
        self.root = Path(root or ROOT / "queue")
        for d in ("jobs", "checkpoints", "locks"):
            (self.root / d).mkdir(parents=True, exist_ok=True)

    # ---- specs and state -------------------------------------------------
    def submit(self, spec: dict) -> dict:
        missing = REQUIRED - set(spec)
        if missing:
            raise ValueError(f"spec missing {sorted(missing)}")
        path = self.root / "jobs" / f"{spec['job_id']}.json"
        if path.exists():
            raise ValueError(f"job {spec['job_id']} already exists (job ids are never reused)")
        spec = {**spec, "state": "queued", "submitted_at": now(), "history": []}
        _atomic_write(path, spec)
        return spec

    def get(self, job_id: str) -> dict:
        return json.loads((self.root / "jobs" / f"{job_id}.json").read_text())

    def _set_state(self, job_id: str, state: str, note: str = "") -> None:
        assert state in STATES
        spec = self.get(job_id)
        spec["history"].append({"at": now(), "from": spec["state"], "to": state, "note": note})
        spec["state"] = state
        _atomic_write(self.root / "jobs" / f"{job_id}.json", spec)

    def _attempt(self, rec: dict) -> None:
        with open(self.root / "attempts.jsonl", "a") as fh:
            fh.write(json.dumps({"at": now(), **rec}, default=str) + "\n")

    def pending(self) -> list[dict]:
        jobs = [json.loads(p.read_text()) for p in (self.root / "jobs").glob("*.json")]
        jobs = [j for j in jobs if j["state"] in ("queued", "checkpointed", "interrupted")]
        return sorted(jobs, key=lambda j: (-j["priority"], j["submitted_at"]))

    def cancel(self, job_id: str, note: str = "") -> None:
        self._set_state(job_id, "canceled", note)

    # ---- checkpoints -----------------------------------------------------
    def ckpt_path(self, job_id: str, step: str) -> Path:
        return self.root / "checkpoints" / job_id / f"{step}.json"

    def done_steps(self, job_id: str) -> dict:
        d = self.root / "checkpoints" / job_id
        return {p.stem: json.loads(p.read_text()) for p in d.glob("*.json")} if d.exists() else {}

    # ---- execution -------------------------------------------------------
    def run(self, job_id: str, fail_after_steps: int | None = None) -> dict:
        """Run (or resume) one job. fail_after_steps simulates a crash, for tests only."""
        spec = self.get(job_id)
        if spec["state"] in ("completed", "canceled"):
            return {"job_id": job_id, "state": spec["state"], "skipped": True}
        lock = self.root / "locks" / f"{job_id}.lock"
        try:
            fd = os.open(lock, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
            os.write(fd, str(os.getpid()).encode())
            os.close(fd)
        except FileExistsError:
            raise RuntimeError(f"job {job_id} is locked by another worker ({lock})")
        runner = RUNNERS[spec["kind"]]
        budget = spec["budget"]
        t0 = time.monotonic()
        done = self.done_steps(job_id)
        ran = 0
        self._set_state(job_id, "running", f"resume with {len(done)} steps done")
        try:
            for step in spec["steps"]:
                if step in done:
                    continue
                if time.monotonic() - t0 > budget.get("max_wall_seconds", float("inf")):
                    raise BudgetExceeded(f"wall-time budget {budget['max_wall_seconds']}s reached")
                if fail_after_steps is not None and ran >= fail_after_steps:
                    raise KeyboardInterrupt("simulated interruption")
                s0 = time.monotonic()
                result = runner(spec, step, done)
                result = {"step": step, "seconds": time.monotonic() - s0, "result": result}
                _atomic_write(self.ckpt_path(job_id, step), result)
                done[step] = result
                ran += 1
                self._set_state(job_id, "checkpointed", step)
            self._set_state(job_id, "completed")
            self._attempt({"job_id": job_id, "outcome": "completed", "steps_run": ran,
                           "seconds": time.monotonic() - t0})
            return {"job_id": job_id, "state": "completed", "steps_run": ran}
        except (KeyboardInterrupt, BudgetExceeded) as e:
            self._set_state(job_id, "interrupted", str(e))
            self._attempt({"job_id": job_id, "outcome": "interrupted", "reason": str(e), "steps_run": ran})
            return {"job_id": job_id, "state": "interrupted", "steps_run": ran, "reason": str(e)}
        except Exception as e:  # noqa: BLE001 - every failure is recorded, then re-raised
            self._set_state(job_id, "failed", repr(e))
            self._attempt({"job_id": job_id, "outcome": "failed", "error": repr(e),
                           "trace": traceback.format_exc()[-2000:], "steps_run": ran})
            raise
        finally:
            lock.unlink(missing_ok=True)


def register(kind: str):
    def deco(fn):
        RUNNERS[kind] = fn
        return fn
    return deco
