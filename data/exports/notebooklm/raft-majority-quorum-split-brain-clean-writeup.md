# Why Requiring a Majority Quorum Prevents Split-Brain During Network Partitions — Clean Companion Writeup

> **Domain:** `mit-65840-distributed-systems-concepts-research` · **Fundamental Limit:** `information` · **Status:** `draft_awaiting_meaning_review`

## 1. Plain-Language Takeaway
**Puzzle:** How can five servers avoid electing two rival bosses when a broken network cable cuts the group in half?

From across a broken cable, a quiet server looks the same as a dead server. Requiring more than half of all servers to vote for a boss guarantees that any two winning groups must overlap by at least one member. That overlap makes it impossible for two isolated sides to crown rival bosses, keeping the record safe. If more than half the servers crash or get separated into tiny pieces, no side can reach a majority and the cluster must pause writes.

## 2. 5-Rung Why-Ladder
1. **What changed:** Raft requires a strict majority of nodes (> N/2) both to elect a leader for a numbered term and to commit any log entry.
2. **Why it helps:** Any two majorities must share at least one overlapping server, so a newly elected leader is guaranteed to see the latest committed entry and two isolated halves can never both commit conflicting writes.
3. **Why that matters:** A network cable cut looks identical to a crashed server from across the wire; without overlapping quorums, both halves would act as leader and corrupt data permanently.
4. **Simple picture:** A five-member board that needs at least three votes to pass a rule: even if the room splits into two separate hallways, at most one hallway can ever have three people.
5. **What would disprove it:** If a partition leaves 2 nodes on one side and 2 nodes on the other in a 4-node cluster, neither side has a strict majority and writes safely stall until connectivity returns.

## 3. Analogy & Where It Breaks
- **Familiar example:** A parliament requiring over 50% of all seats present to pass a law so two rival factions in different rooms cannot pass contradictory laws.
- **Where it breaks:** Raft also checks log freshness during voting so an outdated server with old records cannot win an election even if it asks first.

## 4. Active-Recall Transfer Check
- **Scenario:** A 5-node payment ledger suffers a cable cut separating 2 servers in New York from 3 servers in Virginia.
- **Question:** *Which side can keep accepting payments, and why must the 2-server side refuse writes?*
- **Strong answer:** Allows commits only on the 3-node majority side and explains the pigeonhole overlap property that prevents split-brain.
- **Common misconception:** Lets both sides accept writes independently and tries to merge balances later without conflicts.
