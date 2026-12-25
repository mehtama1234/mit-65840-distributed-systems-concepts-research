# Strict Majority Quorums Prevent Split-Brain Divergence Under Network Partitions

- **review_status:** `draft_awaiting_meaning_review`
- **claims_allowed:** `false`
- **Primary Source:** `raw-material/sources/mit-65840-schedule.html` (SHA-256: `907861ca7e9d06d8c84051805a28308e391bb069684f166b0d74e07e48ac9e31`, `inspection_scope: selected_sections_read` — `LEC 6 (fk): Fault Tolerance: Raft (1)`, `LEC 7 (fk): Fault Tolerance: Raft (2)`, `Lab 3: Raft`, `Lab 4: key-value Raft`)
- **Concept Note:** `analysis/why-ladder/raft-majority-quorum-split-brain.json` (`id: course_concept:mit65840-raft-quorum`, `fundamental_limit: information`)
- **Verification Lab:** `labs/lab01_raft_majority_quorum_split_brain.py`

**Why can a group of servers never safely elect two leaders at the same time, even when a broken network cuts the group into disconnected pieces?**

## 1. How the Mechanism Works (Plain-Language Breakdown)
In an unreliable network, a crashed machine looks identical from the outside to a slow or disconnected machine. If two separated halves of a cluster both declare a leader and accept client writes, the cluster splits into conflicting histories that cannot be merged cleanly.

1. **What changed:** Raft requires a strict majority of all configured nodes (more than `N/2` nodes) both to elect a leader for a numbered term and to commit any log entry.
2. **Why it helps:** Any two strict majorities of an `N`-node cluster must share at least one node. Because they overlap, two disconnected halves can never elect rival leaders in the same term, and any newly elected leader's voting group overlaps with the group that committed earlier entries.
3. **Why that matters (`information`):** Local silence gives a node zero information about whether a peer has crashed or is serving another partition. Quorum overlap turns local uncertainty into a hard global safety rule.
4. **Concrete example:** In a five-member committee that requires three votes to pass a rule, splitting the members into two separate rooms guarantees that at most one room can hold three people.
5. **Disproof test:** In a 4-node cluster split 2-vs-2, neither side holds a strict majority (more than 2), so writes safely pause until connectivity returns. If a system instead allows a 2-of-5 quorum, two sides can elect leaders at once and diverge.

## 2. Course Context & Boundaries
- **MIT 6.5840 Anchors:** `LEC 6` (Raft Extended, Sections 1–5: leader election and log replication), `LEC 7` (Raft Extended, Section 7+: persistence, log compaction, linearizable reads), and `Lab 3: Raft` / `Lab 4: key-value Raft`.
- **Scope Boundary:** Covers crash-stop, non-Byzantine failures (`2f + 1` nodes tolerate `f` crash failures). Malicious or lying nodes require `3f + 1` replicas (`LEC 21: Byzantine Fault Tolerance`). Majority quorum alone is also not enough without Raft's log-up-to-date check during elections, which stops an outdated node from winning a majority vote and overwriting committed entries.

## 3. Deterministic Verification
- **Lab:** `labs/lab01_raft_majority_quorum_split_brain.py` checks all `15` non-trivial partitions of a 5-node cluster and a 2-vs-2 split of a 4-node cluster.
- **Verified Results:** Strict majority (`> N/2`) produces `0` split-brain partitions out of `15` (`N=5`) and `0` active sides in the `N=4` 2-vs-2 split, whereas a `2`-of-`5` quorum produces `10` split-brain partitions out of `15`.
