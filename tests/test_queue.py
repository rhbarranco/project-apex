import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from apex import queue as q  # noqa: E402

CALLS = []


@q.register("toy")
def toy(spec, step, done):
    CALLS.append(step)
    i = int(step.split("_")[1])
    prev = sum(d["result"]["value"] for d in done.values())
    return {"value": i * spec["seed"], "prev_sum": prev}


@q.register("boom")
def boom(spec, step, done):
    raise ValueError("bad input")


def spec(job_id, kind="toy", n=5, budget=None):
    return {"job_id": job_id, "kind": kind, "hypothesis_family": "test", "prereg": "none",
            "priority": 1, "seed": 3, "budget": budget or {"max_wall_seconds": 60},
            "steps": [f"s_{i}" for i in range(n)]}


def results(Q, job):
    return {k: v["result"] for k, v in Q.done_steps(job).items()}


def test_interrupt_and_resume_equals_uninterrupted(tmp_path):
    A, B = q.Queue(tmp_path / "a"), q.Queue(tmp_path / "b")
    A.submit(spec("j")); B.submit(spec("j"))
    A.run("j")
    CALLS.clear()
    r = B.run("j", fail_after_steps=2)
    assert r["state"] == "interrupted" and CALLS == ["s_0", "s_1"]
    CALLS.clear()
    r = B.run("j")
    assert r["state"] == "completed" and CALLS == ["s_2", "s_3", "s_4"]   # no step repeated
    assert results(A, "j") == results(B, "j")
    outcomes = [json.loads(line)["outcome"] for line in open(tmp_path / "b" / "attempts.jsonl")]
    assert outcomes == ["interrupted", "completed"]


def test_completed_job_is_idempotent(tmp_path):
    Q = q.Queue(tmp_path)
    Q.submit(spec("j")); Q.run("j")
    CALLS.clear()
    assert Q.run("j")["skipped"] and CALLS == []


def test_job_ids_never_reused(tmp_path):
    Q = q.Queue(tmp_path)
    Q.submit(spec("j"))
    with pytest.raises(ValueError):
        Q.submit(spec("j"))


def test_lock_blocks_second_worker(tmp_path):
    Q = q.Queue(tmp_path)
    Q.submit(spec("j"))
    (tmp_path / "locks" / "j.lock").write_text("other")
    with pytest.raises(RuntimeError):
        Q.run("j")


def test_failure_recorded_not_hidden(tmp_path):
    Q = q.Queue(tmp_path)
    Q.submit(spec("f", kind="boom"))
    with pytest.raises(ValueError):
        Q.run("f")
    assert Q.get("f")["state"] == "failed"
    rec = json.loads((tmp_path / "attempts.jsonl").read_text().splitlines()[-1])
    assert rec["outcome"] == "failed" and "bad input" in rec["error"]


def test_budget_stop_checkpoints_cleanly(tmp_path):
    Q = q.Queue(tmp_path)
    Q.submit(spec("b", budget={"max_wall_seconds": -1}))
    r = Q.run("b")
    assert r["state"] == "interrupted" and "budget" in r["reason"] and Q.done_steps("b") == {}
