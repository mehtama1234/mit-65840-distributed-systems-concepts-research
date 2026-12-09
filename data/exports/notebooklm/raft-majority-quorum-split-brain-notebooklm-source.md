# mit-65840-distributed-systems-concepts-research — Why Requiring a Majority Quorum Prevents Split-Brain During Network Partitions

# Deep Survey: Raft Majority Quorum & Split-Brain Prevention

## Provenance & Inspection Scope
- **Primary Source:** `raw-material/sources/mit-65840-schedule.html` (SHA-256: `907861ca7e9d06d8c84051805a28308e391bb069684f166b0d74e07e48ac9e31`, `selected_sections_read`: `LEC 6 (fk): Fault Tolerance: Raft (1)`, `LEC 7 (fk): Fault Tolerance: Raft (2)`, `Lab 3: Raft`, `Lab 4: KV Raft`).
- **Prior Concept Packet:** `analysis/why-ladder/raft-majority-quorum-split-brain.json` (`id: course_concept:mit65840-raft-quorum`, `fundamental_limit: information`).

## 1. Core Mechanism & Why-Ladder Analysis
In an asynchronous network, a crashed node is indistinguishable from a slow or partitioned node. If two halves of a partitioned cluster both elect leaders and accept writes, the system suffers split-brain and permanent log divergence.

1. **What changed:** Raft requires a strict majority quorum (`> N/2` nodes) both to elect a leader for a numbered term and to commit any log entry.
2. **Why it helps:** By the pigeonhole principle, any two strict majorities of an `N`-node cluster must intersect in at least one node. Therefore, two isolated partitions can never simultaneously elect rival leaders in the same term or commit conflicting entries, and any newly elected leader's quorum overlaps with the quorum that committed prior entries.
3. **Why that matters (`information`):** Without overlapping quorums, a node cannot know from local silence alone whether a peer has crashed or is serving another partition. Quorum intersection turns local uncertainty into a global safety invariant.
4. **Simple picture:** A five-member board that needs at least three votes to pass a rule: even if the room splits into two separate hallways, at most one hallway can ever have three people.
5. **Disproof test:** In a 4-node cluster partitioned 2-vs-2, neither side holds a strict majority (`> 2`), so writes safely stall until connectivity returns.

## 2. Course Context & Boundaries
- **MIT 6.5840 Anchors:** `LEC 6` (Raft Extended, Sections 1–5: leader election and log replication), `LEC 7` (Raft Extended, Section 7+: persistence, log compaction, linearizable reads), and `Lab 3: Raft` / `Lab 4: KV Raft`.
- **Scope Boundary:** Covers crash-stop, non-Byzantine fault tolerance (`2f + 1` nodes tolerate `f` crash failures). Malicious or Byzantine nodes require `3f + 1` replicas (`LEC 21: Byzantine Fault Tolerance`). Furthermore, majority quorum alone is insufficient without Raft's log-up-to-date check during elections, which prevents an outdated node from winning a majority vote and overwriting committed entries.

## 3. Deterministic Verification Link
- **Lab:** `labs/lab01_raft_majority_quorum_split_brain.py` simulates `N`-node clusters across partitions, verifying that strict majority (`> N/2`) guarantees `<= 1` active leader per term and zero split-brain commits, whereas `<= N/2` quorums allow dual-leader divergence.

---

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
