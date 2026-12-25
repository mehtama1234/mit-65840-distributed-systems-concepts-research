# Two-Phase Commit Guarantees All-or-Nothing Writes at the Cost of Coordinator Blocking

- **review_status:** `draft_awaiting_meaning_review`
- **claims_allowed:** `false`
- **Primary Source:** `raw-material/sources/mit-65840-schedule.html` (SHA-256: `907861ca7e9d06d8c84051805a28308e391bb069684f166b0d74e07e48ac9e31`, `inspection_scope: selected_sections_read` — `LEC 11 (rtm): Distributed Transactions`, `LEC 12 (rtm): Spanner`)
- **Concept Note:** `analysis/why-ladder/two-phase-commit-blocking-limit.json` (`id: course_concept:mit65840-two-phase-commit`, `fundamental_limit: feedback_or_delay`)
- **Verification Lab:** `labs/lab04_two_phase_commit_blocking_limit.py`

**Why must a participant shard freeze its locks and wait when a transaction coordinator vanishes mid-commit?**

## 1. How the Mechanism Works (Plain-Language Breakdown)
When a single transaction updates two independent shards (for example, subtracting from Shard A and adding to Shard B), a one-step write cannot guarantee all-or-nothing outcomes: one shard can succeed while the other aborts or crashes.

1. **What changed:** Two-Phase Commit (2PC) separates durable prepare voting (Phase 1: every participant acquires locks, writes to disk, and votes YES or NO) from the final decision (Phase 2: the coordinator sends COMMIT only if every participant voted YES).
2. **Why it helps:** Once a participant votes YES and writes its prepare record to disk, it promises it can finish the commit even after a crash. That guarantee ensures all shards either commit together or abort together.
3. **Why that matters (`feedback_or_delay`):** After voting YES, a participant sits in an uncertain state until it receives the coordinator's Phase 2 message. If the coordinator crashes before sending Phase 2, participants must hold their locks and wait—they cannot safely abort on their own because another shard may already have committed.
4. **Concrete example:** An officiant asks both partners "do you agree?" and waits for both YES answers before pronouncing them married, so one partner can never walk away half-married.
5. **Disproof test:** If a single non-replicated coordinator crashes right after participants vote YES, participants stay blocked holding locks until the coordinator comes back online.

## 2. Course Context & Boundaries
- **MIT 6.5840 Anchors:** `LEC 11 (rtm): Distributed Transactions` (2PC plus locking) and `LEC 12 (rtm): Spanner` (combining 2PC across shards with Paxos or Raft replication for each shard and for the coordinator).
- **Scope Boundary:** Classic single-coordinator 2PC is a blocking protocol. Production stores such as Spanner eliminate single-point coordinator blocking by replicating both the coordinator and every participant shard with Paxos or Raft.

## 3. Deterministic Verification
- **Lab:** `labs/lab04_two_phase_commit_blocking_limit.py` simulates `100` multi-shard transactions under participant and coordinator crashes.
- **Verified Results:** Naive one-phase writes suffer `23` partial commits out of `100`, whereas 2PC produces `0` partial commits; a single coordinator leaves `6` transactions blocked on crash, whereas a Raft-replicated coordinator leaves `0` blocked.
