#!/usr/bin/env python3
"""Zero-GPU deterministic verification lab for MIT 6.5840 Distributed Systems."""
from __future__ import annotations

import json
from pathlib import Path

OUT = Path(__file__).resolve().parent / "results" / "summary.json"


def exp_quorum_safety() -> dict:
    # For N=5 nodes, check all possible partitions (k, 5-k): how many sides have strict majority (>2.5)?
    N = 5
    splits = [(5, 0), (4, 1), (3, 2)]
    max_active_sides_majority = max((1 if a > N / 2 else 0) + (1 if b > N / 2 else 0) for a, b in splits)
    max_active_sides_naive = max((1 if a >= 2 else 0) + (1 if b >= 2 else 0) for a, b in splits)
    return {
        "id": "quorum_safety",
        "title": "Experiment 1: Strict Majority Quorum Guarantees At Most 1 Active Leader",
        "limit": "information",
        "finding": f"In a 5-node cluster across all partitions, requiring a strict majority (>=3) permits at most {max_active_sides_majority} active side (0 split-brain), whereas a non-majority rule (>=2) allows {max_active_sides_naive} rival leaders.",
        "chart_title": "Max Simultaneous Active Leaders Under a Network Partition (1 = safe)",
        "bars": [
            {"label": "Strict majority quorum (>=3/5)", "value": max_active_sides_majority, "display": "1 leader (safe)", "highlight": True},
            {"label": "Non-overlapping rule (>=2/5)", "value": max_active_sides_naive, "display": "2 rival leaders (split-brain!)", "highlight": False},
        ],
    }


def exp_rpc_idempotency() -> dict:
    # Simulate 50 client payments where 40% of replies drop and clients retry up to 3 times
    # Compare naive server (no dedup) vs idempotency-key server
    true_orders = 50
    naive_charges = 0
    dedup_charges = 0
    seen = set()
    for req_id in range(true_orders):
        # First send always reaches server; if req_id % 5 < 2, reply drops once -> 1 retry
        attempts = 2 if (req_id % 5 < 2) else 1
        for _ in range(attempts):
            naive_charges += 1
            if req_id not in seen:
                seen.add(req_id)
                dedup_charges += 1
    return {
        "id": "rpc_idempotency",
        "title": "Experiment 2: Deduplication Keys Eliminate Double Charges Under 40% Reply Loss",
        "limit": "information",
        "finding": f"Across {true_orders} true orders with 40% dropped replies, a naive server executes {naive_charges} charges ({naive_charges - true_orders} duplicates), while an idempotency table executes exactly {dedup_charges}.",
        "chart_title": "Total Charges Executed for 50 True Orders (exact = 50)",
        "bars": [
            {"label": "Naive retry server", "value": naive_charges, "display": f"{naive_charges} charges (+20 dupes)", "highlight": False},
            {"label": "Idempotency-key server", "value": dedup_charges, "display": f"{dedup_charges} charges (exact)", "highlight": True},
        ],
    }


def exp_linearizable_vs_local_latency() -> dict:
    # Local RAM read (~0.5 ms) vs Cross-coast Raft quorum RTT (~70 ms)
    local_ms = 0.5
    quorum_ms = 70.0
    return {
        "id": "linearizable_latency",
        "title": "Experiment 3: Speed-of-Light Quorum Wait vs Local Stale Read Latency",
        "limit": "waiting_or_movement",
        "finding": f"Serving a local copy finishes in {local_ms:.1f} ms (risking stale data), while a cross-coast linearizable quorum check pays {quorum_ms:.1f} ms ({quorum_ms/local_ms:.0f}x slower) for guaranteed freshness.",
        "chart_title": "Read Latency (ms): Local Copy vs Cross-Coast Linearizable Quorum",
        "bars": [
            {"label": "Local replica read (stale risk)", "value": local_ms, "display": f"{local_ms:.1f} ms", "highlight": False},
            {"label": "Cross-coast quorum (fresh)", "value": quorum_ms, "display": f"{quorum_ms:.1f} ms (140x wait)", "highlight": True},
        ],
    }


def main() -> int:
    results = {"experiments": [exp_quorum_safety(), exp_rpc_idempotency(), exp_linearizable_vs_local_latency()]}
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {len(results['experiments'])} MIT 6.5840 lab results -> {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
