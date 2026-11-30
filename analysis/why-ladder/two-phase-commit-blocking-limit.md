# Why Atomic Multi-Shard Transactions Require a Prepare Vote Before Committing

> **Review status:** `draft_awaiting_meaning_review` | **Claims allowed:** `false`

## Provenance

- **Packet ID:** `course_concept:mit65840-two-phase-commit`
- **Kind:** `course_lecture`
- **Source:** `raw-material/sources/mit-65840-schedule.html`
- **SHA-256:** `907861ca7e9d06d8c84051805a28308e391bb069684f166b0d74e07e48ac9e31`
- **Inspection scope:** `selected_sections_read`

## 5-Rung Why-Ladder

1. **What changed:** Two-phase commit separates durability voting (Phase 1: Prepare and lock on every shard) from the final commit decision (Phase 2: Commit or Abort once all shards say YES).
2. **Why it helps:** Once a shard replies YES in Phase 1, it durably holds locks and promises it can commit even after a crash, guaranteeing all shards either commit together or abort together.
3. **Why that matters (`feedback_or_delay` limit):** Without a durable prepare vote, a money transfer could debit Shard A and crash on Shard B, permanently creating or destroying money.
4. **Simple picture:** A wedding officiant asking both partners 'do you agree?' and waiting for both YES answers before pronouncing them married, so one partner can never walk away half-married.
5. **Disproof test:** If the single coordinator crashes right after participants vote YES, participants must hold locks and block until the coordinator recovers—unless the coordinator itself is replicated via Raft/Paxos.

## MML Layer 1 — Everyday Words First

- **Everyday words:** `lock`, `vote`, `both`, `crash`, `wait`
- **Question & purpose:** How can two separate bank vaults transfer money so both vaults update together or neither updates at all?
- **Plain answer:** Telling both vaults to update at once fails if one vault runs out of funds or suffers a crash halfway through. Instead, split the move into two rounds: first each vault locks the funds and votes ready on disk. Only after both vote ready does the leader send the final go order.
- **Answer-changing condition:** If the single leader crashes right after the ready votes, locked vaults must wait until the leader wakes up unless the leader is replicated.

## MML Layer 2 — Analogy, Boundary & Transfer

- **Familiar situation:** Two couriers locking signed contracts in escrow and releasing both keys only after the escrow agent confirms both envelopes arrived.
- **What the analogy does NOT preserve:** Human escrow agents can pick up the phone to resolve ambiguity, whereas database shards holding locks cannot unilaterally abort after voting YES without risking split state.
- **Unfamiliar transfer puzzle:** A travel booking site must reserve both a flight seat and a hotel room across two different databases. Why does a plain single-phase write fail, and what happens if the coordinator dies mid-protocol?
- **Same mechanism:** Atomic cross-shard updates require durable prepare locking; coordinator failure blocks participants until coordinator recovery or Raft-replicated coordination.

### Transfer Rubric

- **Strong:** Explains Phase 1 prepare/lock + Phase 2 commit for all-or-nothing atomicity, and identifies coordinator blocking (solved by replicating the coordinator with Raft).
- **Partial:** Describes locking both databases without explaining why participants cannot abort unilaterally after voting YES.
- **Misconception:** Thinks retrying writes independently on both databases guarantees all-or-nothing atomicity.

## MML Layer 3 — Precise Terms & Evidence

| Formal term | Everyday anchor |
|---|---|
| **Two-Phase Commit (2PC)** | An atomic commit protocol separating durable prepare voting from the final commit/abort broadcast. |
| **Coordinator blocking** | The stall where prepared participants must hold locks until a crashed coordinator recovers. |

### Evidence Boundaries

- **Boundaries:** Covers 2PC atomicity and blocking from MIT 6.5840; modern systems like Spanner eliminate coordinator single-point blocking by replicating each shard and coordinator via Paxos/Raft.
- **Verification script:** `none`
- **Source spans:**
  - raw-material/sources/mit-65840-schedule.html: Distributed Transactions and Spanner (2PC + Raft/Paxos)
