# Why Requiring a Majority Quorum Prevents Split-Brain During Network Partitions

> **Status:** `draft_awaiting_meaning_review` · `claims_allowed: false` · **Everyday words:** half, vote, boss, overlap, safe

## Layer 1 — Everyday Puzzle & Plain Answer
**Puzzle:** How can five servers avoid electing two rival bosses when a broken network cable cuts the group in half?

From across a broken cable, a quiet server looks the same as a dead server. Requiring more than half of all servers to vote for a boss guarantees that any two winning groups must overlap by at least one member. That overlap makes it impossible for two isolated sides to crown rival bosses, keeping the record safe. If more than half the servers crash or get separated into tiny pieces, no side can reach a majority and the cluster must pause writes.

## 5-Rung Why-Ladder (Fundamental Limit: `information`)
1. **What changed:** Raft requires a strict majority of nodes (> N/2) both to elect a leader for a numbered term and to commit any log entry.
2. **Why it helps:** Any two majorities must share at least one overlapping server, so a newly elected leader is guaranteed to see the latest committed entry and two isolated halves can never both commit conflicting writes.
3. **Why that matters:** A network cable cut looks identical to a crashed server from across the wire; without overlapping quorums, both halves would act as leader and corrupt data permanently.
4. **Simple picture:** A five-member board that needs at least three votes to pass a rule: even if the room splits into two separate hallways, at most one hallway can ever have three people.
5. **What would disprove it:** If a partition leaves 2 nodes on one side and 2 nodes on the other in a 4-node cluster, neither side has a strict majority and writes safely stall until connectivity returns.

## Layer 2 — Familiar Example, Break Point & Transfer Check
- **Familiar situation:** A parliament requiring over 50% of all seats present to pass a law so two rival factions in different rooms cannot pass contradictory laws.
- **Where the analogy breaks:** Raft also checks log freshness during voting so an outdated server with old records cannot win an election even if it asks first.
- **Boundary / counterexample:** Crash-stop non-Byzantine fault model: 2f+1 servers tolerate f crash failures, but malicious Byzantine nodes require 3f+1 replicas.
- **Transfer puzzle:** A 5-node payment ledger suffers a cable cut separating 2 servers in New York from 3 servers in Virginia. *Which side can keep accepting payments, and why must the 2-server side refuse writes?*
  - *Strong answer:* Allows commits only on the 3-node majority side and explains the pigeonhole overlap property that prevents split-brain.
  - *Common misconception:* Lets both sides accept writes independently and tries to merge balances later without conflicts.

## Layer 3 — Technical Names & Provenance
- **Technical names:** **Quorum intersection** (two > N/2 vote groups always overlap by at least one server), **Split-brain** (two isolated bosses writing conflicting records at the same time)
- **Source:** `raw-material/sources/mit-65840-schedule.html` (SHA-256: `907861ca7e9d06d8…`)
- **What proof does not establish:** Does not cover Byzantine (malicious) faults or guarantee liveness when fewer than > N/2 nodes can communicate.
