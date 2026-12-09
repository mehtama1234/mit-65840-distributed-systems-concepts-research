"""Lab 02: Idempotency and duplicate RPC detection over a lossy network."""
from __future__ import annotations

import random


def simulate() -> dict:
    rng = random.Random(65840)
    num_ops = 200
    drop_req_prob = 0.2
    drop_reply_prob = 0.25

    naive_balance = 0
    dedup_balance = 0
    seen_seq: dict[tuple[int, int], int] = {}
    total_retries = 0

    for seq in range(1, num_ops + 1):
        client_id = 1
        # Simulate naive client/server (no dedup table)
        while True:
            if rng.random() < drop_req_prob:
                total_retries += 1
                continue
            naive_balance += 1
            if rng.random() < drop_reply_prob:
                total_retries += 1
                continue
            break

    # Reset RNG for identical loss pattern with deduplication table
    rng = random.Random(65840)
    dedup_hits = 0
    for seq in range(1, num_ops + 1):
        key = (1, seq)
        while True:
            if rng.random() < drop_req_prob:
                continue
            if key in seen_seq:
                dedup_hits += 1
            else:
                dedup_balance += 1
                seen_seq[key] = dedup_balance
            if rng.random() < drop_reply_prob:
                continue
            break

    passed = dedup_balance == num_ops and naive_balance > num_ops
    return {
        "lab_id": "lab02_idempotency_and_duplicate_rpc_detection",
        "title": "At-Most-Once RPC Deduplication Over Lossy Network",
        "passed": passed,
        "metrics": {
            "expected_ops": num_ops,
            "naive_retry_balance": naive_balance,
            "dedup_table_balance": dedup_balance,
            "dedup_cache_hits": dedup_hits,
            "total_network_retries": total_retries,
        },
        "summary": "Deduplication by (client_id, seq_num) preserves exact state (200) despite dropped replies, while naive retries over-count.",
    }


if __name__ == "__main__":
    print(simulate())
