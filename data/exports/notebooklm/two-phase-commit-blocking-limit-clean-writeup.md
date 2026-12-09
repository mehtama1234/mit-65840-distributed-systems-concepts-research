# Why Atomic Multi-Shard Transactions Require a Prepare Vote Before Committing — Clean Companion Writeup

> **Domain:** `mit-65840-distributed-systems-concepts-research` · **Fundamental Limit:** `feedback_or_delay` · **Status:** `draft_awaiting_meaning_review`

## 1. Plain-Language Takeaway
**Puzzle:** How can two separate bank vaults transfer money so both vaults update together or neither updates at all?

Telling both vaults to update at once fails if one vault runs out of funds or suffers a crash halfway through. Instead, split the move into two rounds: first each vault locks the funds and votes ready on disk. Only after both vote ready does the leader send the final go order. If the single leader crashes right after the ready votes, locked vaults must wait until the leader wakes up unless the leader is replicated.

## 2. 5-Rung Why-Ladder
1. **What changed:** Two-phase commit separates durability voting (Phase 1: Prepare and lock on every shard) from the final commit decision (Phase 2: Commit or Abort once all shards say YES).
2. **Why it helps:** Once a shard replies YES in Phase 1, it durably holds locks and promises it can commit even after a crash, guaranteeing all shards either commit together or abort together.
3. **Why that matters:** Without a durable prepare vote, a money transfer could debit Shard A and crash on Shard B, permanently creating or destroying money.
4. **Simple picture:** A wedding officiant asking both partners 'do you agree?' and waiting for both YES answers before pronouncing them married, so one partner can never walk away half-married.
5. **What would disprove it:** If the single coordinator crashes right after participants vote YES, participants must hold locks and block until the coordinator recovers—unless the coordinator itself is replicated via Raft/Paxos.

## 3. Analogy & Where It Breaks
- **Familiar example:** Two couriers locking signed contracts in escrow and releasing both keys only after the escrow agent confirms both envelopes arrived.
- **Where it breaks:** Human escrow agents can pick up the phone to resolve ambiguity, whereas database shards holding locks cannot unilaterally abort after voting YES without risking split state.

## 4. Active-Recall Transfer Check
- **Scenario:** A travel booking site must reserve both a flight seat and a hotel room across two different databases.
- **Question:** *Why does a plain single-phase write fail, and what happens if the coordinator dies mid-protocol?*
- **Strong answer:** Explains Phase 1 prepare/lock + Phase 2 commit for all-or-nothing atomicity, and identifies coordinator blocking (solved by replicating the coordinator with Raft).
- **Common misconception:** Thinks retrying writes independently on both databases guarantees all-or-nothing atomicity.
