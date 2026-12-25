# Global Real-Time Ordering Forces Every Fresh Read to Pay Cross-Region Travel Time

- **review_status:** `draft_awaiting_meaning_review`
- **claims_allowed:** `false`
- **Primary Source:** `raw-material/sources/mit-65840-schedule.html` (SHA-256: `907861ca7e9d06d8c84051805a28308e391bb069684f166b0d74e07e48ac9e31`, `inspection_scope: selected_sections_read` — `LEC 8 (rtm): Consistency and Linearizability`, `LEC 9 (fk): Zookeeper`, `LEC 12 (rtm): Spanner`)
- **Concept Note:** `analysis/why-ladder/linearizability-vs-eventual-consistency.json` (`id: course_concept:mit65840-linearizability-tradeoff`, `fundamental_limit: waiting_or_movement`)
- **Verification Lab:** `labs/lab03_linearizability_vs_eventual_consistency.py`

**Why is it physically impossible for a distributed store to serve instant local reads everywhere while guaranteeing that every reader sees the newest write?**

## 1. How the Mechanism Works (Plain-Language Breakdown)
Applications often want both instant local reads and a single globally up-to-date view of shared data. Physical signal travel time across network links sets a hard floor on how fast separated machines can coordinate.

1. **What changed:** Linearizable systems route reads and writes through a consensus leader, a quorum check, or a bounded-clock lease so every operation takes effect at one atomic instant consistent with real-time order.
2. **Why it helps:** Callers can reason about the store as a single up-to-date machine, preventing stale reads that break lock ownership, unique names, or account balances.
3. **Why that matters (`waiting_or_movement`):** The speed of light across geographic distance sets a physical minimum wait time for cross-node checks. Skipping that wait by reading an uncoordinated local copy necessarily risks returning old data.
4. **Concrete example:** Calling a central ticket desk to confirm the last front-row seat is free takes a phone call but never double-books the seat, whereas reading a printed list on a local desk is instant but can sell an already-taken seat.
5. **Disproof test:** If a follower answers reads from local memory without checking a leader lease or quorum, it returns stale data whenever a network split separates it from a newer leader.

## 2. Course Context & Boundaries
- **MIT 6.5840 Anchors:** `LEC 8 (rtm): Consistency and Linearizability`, `LEC 9 (fk): Zookeeper` (linearizable writes, FIFO or stale reads unless `sync`), and `LEC 12 (rtm): Spanner` (TrueTime clock-uncertainty wait).
- **Scope Boundary:** Immutable data (write-once files, content-addressed logs) can be served from any local copy with zero wait and zero staleness. Read-only leader leases can also remove quorum round trips for reads, but only while bounded clock-drift assumptions hold.

## 3. Deterministic Verification
- **Lab:** `labs/lab03_linearizability_vs_eventual_consistency.py` simulates `500` cross-region reads under network propagation delay.
- **Verified Results:** Local reads average `0.5` ms but return `321` stale reads out of `500`, while linearizable reads return `0` stale reads at an average latency of `70.0` ms.
