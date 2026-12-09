# Deep Survey: Linearizability vs. Eventual Consistency

## Provenance & Inspection Scope
- **Primary Source:** `raw-material/sources/mit-65840-schedule.html` (SHA-256: `907861ca7e9d06d8c84051805a28308e391bb069684f166b0d74e07e48ac9e31`, `selected_sections_read`: `LEC 8 (rtm): Consistency and Linearizability`, `LEC 9 (fk): Zookeeper`, `LEC 12 (rtm): Spanner`).
- **Prior Concept Packet:** `analysis/why-ladder/linearizability-vs-eventual-consistency.json` (`id: course_concept:mit65840-linearizability-tradeoff`, `fundamental_limit: waiting_or_movement`).

## 1. Core Mechanism & Why-Ladder Analysis
Distributed applications often want both instant local reads and a single globally consistent view of data. However, physical signal propagation across network links imposes a hard floor on coordination latency.

1. **What changed:** Linearizable systems route reads and writes through a consensus leader or quorum check (or bounded-clock lease) so every operation appears to take effect at one atomic instant consistent with real-time ordering.
2. **Why it helps:** Callers can reason as if they interact with a single up-to-date machine, preventing stale reads that break lock ownership, uniqueness constraints, or account balances.
3. **Why that matters (`waiting_or_movement`):** The speed of light across geographic regions sets a physical minimum wait time for cross-node coordination. Avoiding that wait by reading an uncoordinated local replica necessarily risks returning stale state.
4. **Simple picture:** Calling the main box office to verify the last front-row seat is still free (slow phone call, never oversells) versus reading a local printed seating chart on your desk (instant, might sell the same seat twice).
5. **Disproof test:** If a follower serves reads from local memory without checking a leader lease or quorum, it returns stale data whenever a partition isolates it from a newer leader.

## 2. Course Context & Boundaries
- **MIT 6.5840 Anchors:** `LEC 8 (rtm): Consistency and Linearizability`, `LEC 9 (fk): Zookeeper` (linearizable writes, FIFO/stale reads unless `sync`), and `LEC 12 (rtm): Spanner` (TrueTime clock-uncertainty wait).
- **Scope Boundary:** Immutable data (write-once blobs, content-addressed logs) can be served from any local replica with zero coordination wait and zero staleness. Read-only leader leases can also eliminate quorum RTTs for reads, but only while bounded clock-drift assumptions hold.

## 3. Deterministic Verification Link
- **Lab:** `labs/lab03_linearizability_vs_eventual_consistency.py` simulates cross-region reads under network propagation delay, measuring stale-read rate vs. read latency for uncoordinated local reads vs. quorum/leader-checked linearizable reads.
