# Why Requiring a Majority Quorum Prevents Split-Brain During Network Partitions

> **Review status:** `draft_awaiting_meaning_review` | **Claims allowed:** `false`

## Provenance

- **Packet ID:** `course_concept:mit65840-raft-quorum`
- **Kind:** `course_lecture`
- **Source:** `raw-material/sources/mit-65840-schedule.html`
- **SHA-256:** `907861ca7e9d06d8c84051805a28308e391bb069684f166b0d74e07e48ac9e31`
- **Inspection scope:** `selected_sections_read`

## 5-Rung Why-Ladder

1. **What changed:** Raft requires a strict majority of nodes (> N/2) both to elect a leader for a numbered term and to commit any log entry.
2. **Why it helps:** Any two majorities must share at least one overlapping server, so a newly elected leader is guaranteed to see the latest committed entry and two isolated halves can never both commit conflicting writes.
3. **Why that matters (`information` limit):** A network cable cut looks identical to a crashed server from across the wire; without overlapping quorums, both halves would act as leader and corrupt data permanently.
4. **Simple picture:** A five-member board that needs at least three votes to pass a rule: even if the room splits into two separate hallways, at most one hallway can ever have three people.
5. **Disproof test:** If a partition leaves 2 nodes on one side and 2 nodes on the other in a 4-node cluster, neither side has a strict majority and writes safely stall until connectivity returns.

## MML Layer 1 — Everyday Words First

- **Everyday words:** `half`, `vote`, `boss`, `overlap`, `safe`
- **Question & purpose:** How can five servers avoid electing two rival bosses when a broken network cable cuts the group in half?
- **Plain answer:** From across a broken cable, a quiet server looks the same as a dead server. Requiring more than half of all servers to vote for a boss guarantees that any two winning groups must overlap by at least one member. That overlap makes it impossible for two isolated sides to crown rival bosses, keeping the record safe.
- **Answer-changing condition:** If more than half the servers crash or get separated into tiny pieces, no side can reach a majority and the cluster must pause writes.

## MML Layer 2 — Analogy, Boundary & Transfer

- **Familiar situation:** A parliament requiring over 50% of all seats present to pass a law so two rival factions in different rooms cannot pass contradictory laws.
- **What the analogy does NOT preserve:** Raft also checks log freshness during voting so an outdated server with old records cannot win an election even if it asks first.
- **Unfamiliar transfer puzzle:** A 5-node payment ledger suffers a cable cut separating 2 servers in New York from 3 servers in Virginia. Which side can keep accepting payments, and why must the 2-server side refuse writes?
- **Same mechanism:** Only the 3-node side holds a strict majority (> 5/2); refusing writes on the 2-node minority prevents divergent payment histories.

### Transfer Rubric

- **Strong:** Allows commits only on the 3-node majority side and explains the pigeonhole overlap property that prevents split-brain.
- **Partial:** Picks the 3-node side because it is bigger without explaining majority intersection.
- **Misconception:** Lets both sides accept writes independently and tries to merge balances later without conflicts.

## MML Layer 3 — Precise Terms & Evidence

| Formal term | Everyday anchor |
|---|---|
| **Quorum intersection** | The pigeonhole guarantee that any two strict majorities of N nodes share at least one node. |
| **Split-brain** | Catastrophic failure where two partitioned leaders accept conflicting writes simultaneously. |

### Evidence Boundaries

- **Boundaries:** Covers crash-stop non-Byzantine Raft consensus from MIT 6.5840; malicious Byzantine nodes require 3f+1 replicas.
- **Verification script:** `experiments/run_all.py`
- **Source spans:**
  - raw-material/sources/mit-65840-schedule.html: Lectures 6–7 Fault Tolerance: Raft
