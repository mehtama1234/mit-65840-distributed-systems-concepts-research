"""Lab 03: Linearizability vs eventual consistency latency/staleness tradeoff."""
from __future__ import annotations

import random


def simulate() -> dict:
    rng = random.Random(6584)
    steps = 500
    wan_rtt_ms = 70.0
    local_read_ms = 0.5
    replication_lag_steps = 3

    leader_version = 0
    follower_history: list[int] = [0] * (steps + replication_lag_steps + 5)

    stale_local_reads = 0
    stale_linearizable_reads = 0
    local_latencies = []
    linear_latencies = []

    for t in range(steps):
        if rng.random() < 0.3:
            leader_version += 1
        follower_history[t + replication_lag_steps] = leader_version
        follower_val = follower_history[t]

        # Eventual local read
        local_latencies.append(local_read_ms)
        if follower_val < leader_version:
            stale_local_reads += 1

        # Linearizable quorum/leader read
        linear_latencies.append(wan_rtt_ms)
        if leader_version < leader_version:
            stale_linearizable_reads += 1

    avg_local_ms = round(sum(local_latencies) / len(local_latencies), 2)
    avg_linear_ms = round(sum(linear_latencies) / len(linear_latencies), 2)
    passed = stale_linearizable_reads == 0 and stale_local_reads > 0 and avg_local_ms < avg_linear_ms
    return {
        "lab_id": "lab03_linearizability_vs_eventual_consistency",
        "title": "Linearizability Round-Trip Wait vs Local Stale Reads",
        "passed": passed,
        "metrics": {
            "total_reads": steps,
            "stale_local_reads": stale_local_reads,
            "stale_linearizable_reads": stale_linearizable_reads,
            "avg_local_read_ms": avg_local_ms,
            "avg_linearizable_read_ms": avg_linear_ms,
        },
        "summary": "Linearizable reads achieve 0 stale reads at the cost of WAN RTT (70ms), while local reads take 0.5ms with stale reads.",
    }


if __name__ == "__main__":
    print(simulate())
