# Deep Survey: Two-Phase Commit & Coordinator Blocking Limit

## Provenance & Inspection Scope
- **Primary Source:** `raw-material/sources/mit-65840-schedule.html` (SHA-256: `907861ca7e9d06d8c84051805a28308e391bb069684f166b0d74e07e48ac9e31`, `selected_sections_read`: `LEC 11 (rtm): Distributed Transactions`, `LEC 12 (rtm): Spanner`).
- **Prior Concept Packet:** `analysis/why-ladder/two-phase-commit-blocking-limit.json` (`id: course_concept:mit65840-two-phase-commit`, `fundamental_limit: feedback_or_delay`).

## 1. Core Mechanism & Why-Ladder Analysis
When a transaction spans multiple independent shards (e.g., debiting Shard A and crediting Shard B), a single-phase write cannot guarantee all-or-nothing atomicity: one shard may succeed while the other aborts or crashes.

1. **What changed:** Two-Phase Commit (2PC) separates durable prepare voting (Phase 1: every participant acquires locks, writes to disk, and votes YES/NO) from the final commit/abort decision (Phase 2: coordinator broadcasts COMMIT only if all participants voted YES).
2. **Why it helps:** Once a participant votes YES and writes its prepare record to disk, it promises it can commit even after a crash. This ensures all shards either commit together or abort together.
3. **Why that matters (`feedback_or_delay`):** After voting YES, a participant is in an uncertain state until it hears the coordinator's Phase 2 decision. If the coordinator crashes before broadcasting Phase 2, participants must hold locks and block—they cannot unilaterally abort without risking split state with another shard that already committed.
4. **Simple picture:** A wedding officiant asking both partners "do you agree?" and waiting for both YES answers before pronouncing them married, so one partner can never walk away half-married.
5. **Disproof test:** If a single non-replicated coordinator crashes immediately after participants vote YES, participants remain blocked holding locks until the coordinator recovers.

## 2. Course Context & Boundaries
- **MIT 6.5840 Anchors:** `LEC 11 (rtm): Distributed Transactions` (2PC + locking) and `LEC 12 (rtm): Spanner` (combining 2PC across shards with Paxos/Raft replication per shard and coordinator).
- **Scope Boundary:** Classic single-coordinator 2PC is a blocking protocol. Production systems like Spanner eliminate single-point coordinator blocking by replicating both the coordinator and every participant shard with Paxos/Raft.

## 3. Deterministic Verification Link
- **Lab:** `labs/lab04_two_phase_commit_blocking_limit.py` simulates multi-shard transactions under participant/coordinator crashes, showing zero partial-commit violations under 2PC and quantifying lock-blocking when a single coordinator fails vs. non-blocking progress when the coordinator is Raft-replicated.
