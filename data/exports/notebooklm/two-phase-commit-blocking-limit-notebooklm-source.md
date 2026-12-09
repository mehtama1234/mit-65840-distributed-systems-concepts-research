# mit-65840-distributed-systems-concepts-research — Why Atomic Multi-Shard Transactions Require a Prepare Vote Before Committing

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

---

# Why Atomic Multi-Shard Transactions Require a Prepare Vote Before Committing

> **Status:** `draft_awaiting_meaning_review` · `claims_allowed: false` · **Everyday words:** lock, vote, both, crash, wait

## Layer 1 — Everyday Puzzle & Plain Answer
**Puzzle:** How can two separate bank vaults transfer money so both vaults update together or neither updates at all?

Telling both vaults to update at once fails if one vault runs out of funds or suffers a crash halfway through. Instead, split the move into two rounds: first each vault locks the funds and votes ready on disk. Only after both vote ready does the leader send the final go order. If the single leader crashes right after the ready votes, locked vaults must wait until the leader wakes up unless the leader is replicated.

## 5-Rung Why-Ladder (Fundamental Limit: `feedback_or_delay`)
1. **What changed:** Two-phase commit separates durability voting (Phase 1: Prepare and lock on every shard) from the final commit decision (Phase 2: Commit or Abort once all shards say YES).
2. **Why it helps:** Once a shard replies YES in Phase 1, it durably holds locks and promises it can commit even after a crash, guaranteeing all shards either commit together or abort together.
3. **Why that matters:** Without a durable prepare vote, a money transfer could debit Shard A and crash on Shard B, permanently creating or destroying money.
4. **Simple picture:** A wedding officiant asking both partners 'do you agree?' and waiting for both YES answers before pronouncing them married, so one partner can never walk away half-married.
5. **What would disprove it:** If the single coordinator crashes right after participants vote YES, participants must hold locks and block until the coordinator recovers—unless the coordinator itself is replicated via Raft/Paxos.

## Layer 2 — Familiar Example, Break Point & Transfer Check
- **Familiar situation:** Two couriers locking signed contracts in escrow and releasing both keys only after the escrow agent confirms both envelopes arrived.
- **Where the analogy breaks:** Human escrow agents can pick up the phone to resolve ambiguity, whereas database shards holding locks cannot unilaterally abort after voting YES without risking split state.
- **Boundary / counterexample:** Classic single-coordinator 2PC blocks if the coordinator dies after Phase 1; systems like Spanner eliminate single-point blocking by replicating both shards and coordinator with Paxos/Raft.
- **Transfer puzzle:** A travel booking site must reserve both a flight seat and a hotel room across two different databases. *Why does a plain single-phase write fail, and what happens if the coordinator dies mid-protocol?*
  - *Strong answer:* Explains Phase 1 prepare/lock + Phase 2 commit for all-or-nothing atomicity, and identifies coordinator blocking (solved by replicating the coordinator with Raft).
  - *Common misconception:* Thinks retrying writes independently on both databases guarantees all-or-nothing atomicity.

## Layer 3 — Technical Names & Provenance
- **Technical names:** **Two-Phase Commit (2PC)** (splitting a multi-vault update into a durable lock-and-vote round then a final go round), **Coordinator blocking** (locked vaults waiting indefinitely when a single leader crashes mid-round)
- **Source:** `raw-material/sources/mit-65840-schedule.html` (SHA-256: `907861ca7e9d06d8…`)
- **What proof does not establish:** Does not provide non-blocking progress without replicating the coordinator.
