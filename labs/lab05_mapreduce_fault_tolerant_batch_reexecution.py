"""Zero-GPU lab: MapReduce speculative re-execution and side-effect corruption boundary."""
from __future__ import annotations


def _run_batch(
    n_tasks: int,
    straggler_idx: int,
    straggler_slowdown: float,
    speculative_backup: bool,
    pure_atomic_commit: bool,
) -> dict:
    normal_time = 1.0
    total_committed_sum = 0
    expected_sum = n_tasks  # each task contributes 1
    duplicate_writes = 0

    task_finish_times = []
    for i in range(n_tasks):
        t = normal_time * straggler_slowdown if i == straggler_idx else normal_time
        if speculative_backup and i == straggler_idx:
            # Backup starts at t=1.2 and finishes at t=2.2, racing the 10.0 straggler
            backup_finish = 1.2 + normal_time
            effective_finish = min(t, backup_finish)
            task_finish_times.append(effective_finish)
            if pure_atomic_commit:
                total_committed_sum += 1
            else:
                # Non-atomic external side effect: both original and backup write!
                total_committed_sum += 2
                duplicate_writes += 1
        else:
            task_finish_times.append(t)
            total_committed_sum += 1

    return {
        "job_time": max(task_finish_times),
        "expected_sum": expected_sum,
        "actual_sum": total_committed_sum,
        "duplicate_writes": duplicate_writes,
        "clean_result": total_committed_sum == expected_sum,
    }


def simulate() -> dict:
    """Verify speculative re-execution cures stragglers and test side-effect corruption boundary."""
    n_tasks = 100
    no_backup = _run_batch(n_tasks, straggler_idx=99, straggler_slowdown=10.0, speculative_backup=False, pure_atomic_commit=True)
    with_backup = _run_batch(n_tasks, straggler_idx=99, straggler_slowdown=10.0, speculative_backup=True, pure_atomic_commit=True)
    assert no_backup["job_time"] == 10.0
    assert with_backup["job_time"] == 2.2 and with_backup["clean_result"]

    # Boundary sweep: crash/straggler rate + pure_atomic_commit vs impure side-effecting tasks
    sweep = []
    for pure in [True, False]:
        res = _run_batch(n_tasks, straggler_idx=99, straggler_slowdown=10.0, speculative_backup=True, pure_atomic_commit=pure)
        sweep.append({
            "pure_atomic_commit": pure,
            "job_time": res["job_time"],
            "duplicate_writes": res["duplicate_writes"],
            "clean_result": res["clean_result"],
        })

    assert sweep[0]["clean_result"] is True and sweep[1]["clean_result"] is False
    return {
        "lab_id": "lab05_mapreduce_fault_tolerant_batch_reexecution",
        "topic": "mapreduce-fault-tolerant-batch-reexecution",
        "status": "passed",
        "metrics": {
            "no_backup_job_time": no_backup["job_time"],
            "speculative_backup_job_time": with_backup["job_time"],
            "tail_speedup_x": round(no_backup["job_time"] / with_backup["job_time"], 2),
            "boundary_sweep": sweep,
        },
        "verified_claim": (
            f"Speculative backup execution cuts 10x straggler job time from {no_backup['job_time']}s "
            f"to {with_backup['job_time']}s cleanly when atomic; impure external side effects corrupt output "
            f"with duplicate writes."
        ),
    }


if __name__ == "__main__":
    print(simulate())
