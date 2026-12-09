# mit-65840-distributed-systems-concepts-research — Why Strong Global Ordering Always Costs Network Round-Trip Waiting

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

---

# Why Strong Global Ordering Always Costs Network Round-Trip Waiting

> **Status:** `draft_awaiting_meaning_review` · `claims_allowed: false` · **Everyday words:** local, fresh, wait, copy, wire

## Layer 1 — Everyday Puzzle & Plain Answer
**Puzzle:** Why can't a global database be both instant at every local office and always 100% up to date everywhere at once?

Signals take real time to cross a wire between distant cities. Answering immediately from a local copy skips the wait, but risks handing out stale data written seconds ago across the ocean. Guaranteeing a fresh global answer forces you to wait for a wire check with the master group. For data that never changes once written, any local copy is always fresh with zero wire wait.

## 5-Rung Why-Ladder (Fundamental Limit: `waiting_or_movement`)
1. **What changed:** Linearizable systems route reads and writes through a consensus leader or quorum check so every operation appears to take effect at one atomic instant in real time.
2. **Why it helps:** Applications can reason as if they are talking to one single up-to-date machine, preventing stale reads that violate invariants like double-spending or lock ownership.
3. **Why that matters:** The speed of light across data centers sets a hard minimum wait time for cross-region coordination, forcing a fundamental tradeoff between fresh global truth and local read speed.
4. **Simple picture:** Checking the one master whiteboard in headquarters before selling the last concert ticket (slow phone call, never oversells) versus reading a local photocopy on your desk (instant, might sell the same seat twice).
5. **What would disprove it:** If a follower serves reads straight from its local memory without checking the leader's lease or quorum, it returns stale data whenever a partition isolates it from a newer leader.

## Layer 2 — Familiar Example, Break Point & Transfer Check
- **Familiar situation:** Calling the main box office to verify the last front-row seat is still free versus trusting yesterday's printed seating chart.
- **Where the analogy breaks:** Physical seats are easy to reconcile manually, whereas concurrent software locks and bank balances break silently if two callers read stale state.
- **Boundary / counterexample:** Immutable content-addressed data never goes stale, and read leases can skip quorum RTTs only while bounded clock-drift guarantees hold.
- **Transfer puzzle:** A social network stores user password resets and 'like' counts in two separate services. *Which service needs linearizable reads, which can safely serve fast local copies, and why?*
  - *Strong answer:* Assigns linearizable coordination to password resets (security invariant) and local/eventual reads to like counts (latency priority), citing network round-trip cost.
  - *Common misconception:* Thinks better networking software can make cross-ocean strongly consistent reads as fast as local RAM.

## Layer 3 — Technical Names & Provenance
- **Technical names:** **Linearizability** (every read sees the freshest completed write as if on one machine), **PACELC tradeoff** (the law trading local speed against global freshness across wires)
- **Source:** `raw-material/sources/mit-65840-schedule.html` (SHA-256: `907861ca7e9d06d8…`)
- **What proof does not establish:** Does not mean weak consistency is always wrong; many read-heavy counters intentionally trade freshness for low latency.
