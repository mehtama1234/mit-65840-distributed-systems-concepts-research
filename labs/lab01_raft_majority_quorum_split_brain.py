"""Lab 01: Raft majority quorum vs non-majority split-brain simulation."""
from __future__ import annotations

from itertools import combinations


def simulate() -> dict:
    # Test all non-trivial 2-way partitions of a 5-node and 4-node cluster
    n5_nodes = {0, 1, 2, 3, 4}
    majority_5 = 3
    non_majority_5 = 2

    split_brain_with_majority = 0
    split_brain_without_majority = 0
    partitions_checked = 0

    for k in range(1, 3):
        for part_a in combinations(n5_nodes, k):
            part_b = n5_nodes - set(part_a)
            partitions_checked += 1
            if len(part_a) >= majority_5 and len(part_b) >= majority_5:
                split_brain_with_majority += 1
            if len(part_a) >= non_majority_5 and len(part_b) >= non_majority_5:
                split_brain_without_majority += 1

    # 4-node 2-vs-2 partition: strict majority (> 2 = 3) stalls both sides safely
    n4_part_a, n4_part_b = 2, 2
    n4_majority = 3
    n4_active_sides = int(n4_part_a >= n4_majority) + int(n4_part_b >= n4_majority)

    passed = (
        split_brain_with_majority == 0
        and split_brain_without_majority > 0
        and n4_active_sides == 0
    )
    return {
        "lab_id": "lab01_raft_majority_quorum_split_brain",
        "title": "Raft Majority Quorum Split-Brain Prevention",
        "passed": passed,
        "metrics": {
            "partitions_checked_n5": partitions_checked,
            "split_brain_with_majority_quorum": split_brain_with_majority,
            "split_brain_with_2_of_5_quorum": split_brain_without_majority,
            "n4_2v2_active_sides": n4_active_sides,
        },
        "summary": "Strict majority (> N/2) guarantees zero dual-leader partitions, whereas <= N/2 allows split-brain.",
    }


if __name__ == "__main__":
    print(simulate())
