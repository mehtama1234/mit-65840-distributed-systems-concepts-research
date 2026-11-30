# Why Strong Global Ordering Always Costs Network Round-Trip Waiting

> **Review status:** `draft_awaiting_meaning_review` | **Claims allowed:** `false`

## Provenance

- **Packet ID:** `course_concept:mit65840-linearizability-tradeoff`
- **Kind:** `course_lecture`
- **Source:** `raw-material/sources/mit-65840-schedule.html`
- **SHA-256:** `907861ca7e9d06d8c84051805a28308e391bb069684f166b0d74e07e48ac9e31`
- **Inspection scope:** `selected_sections_read`

## 5-Rung Why-Ladder

1. **What changed:** Linearizable systems route reads and writes through a consensus leader or quorum check so every operation appears to take effect at one atomic instant in real time.
2. **Why it helps:** Applications can reason as if they are talking to one single up-to-date machine, preventing stale reads that violate invariants like double-spending or lock ownership.
3. **Why that matters (`waiting_or_movement` limit):** The speed of light across data centers sets a hard minimum wait time for cross-region coordination, forcing a fundamental tradeoff between fresh global truth and local read speed.
4. **Simple picture:** Checking the one master whiteboard in headquarters before selling the last concert ticket (slow phone call, never oversells) versus reading a local photocopy on your desk (instant, might sell the same seat twice).
5. **Disproof test:** If a follower serves reads straight from its local memory without checking the leader's lease or quorum, it returns stale data whenever a partition isolates it from a newer leader.

## MML Layer 1 — Everyday Words First

- **Everyday words:** `local`, `fresh`, `wait`, `copy`, `wire`
- **Question & purpose:** Why can't a global database be both instant at every local office and always 100% up to date everywhere at once?
- **Plain answer:** Signals take real time to cross a wire between distant cities. Answering immediately from a local copy skips the wait, but risks handing out stale data written seconds ago across the ocean. Guaranteeing a fresh global answer forces you to wait for a wire check with the master group.
- **Answer-changing condition:** For data that never changes once written—like immutable photos or archived logs—any local copy is always fresh with zero wire wait.

## MML Layer 2 — Analogy, Boundary & Transfer

- **Familiar situation:** Calling the main box office to verify the last front-row seat is still free versus trusting yesterday's printed seating chart.
- **What the analogy does NOT preserve:** Physical seats are easy to reconcile manually, whereas concurrent software locks and bank balances break silently if two callers read stale state.
- **Unfamiliar transfer puzzle:** A social network stores user password resets and 'like' counts in two separate services. Which service needs linearizable reads and which can safely serve fast local eventual copies?
- **Same mechanism:** Security-critical invariants (password revocations) require fresh quorum checks; approximate counters tolerate bounded staleness for low latency.

### Transfer Rubric

- **Strong:** Assigns linearizable coordination to password resets (security invariant) and local/eventual reads to like counts (latency priority), citing network round-trip cost.
- **Partial:** Picks the right services without linking the choice to the speed-of-light coordination wait vs stale-read risk.
- **Misconception:** Thinks better networking software can make cross-ocean strongly consistent reads as fast as local RAM.

## MML Layer 3 — Precise Terms & Evidence

| Formal term | Everyday anchor |
|---|---|
| **Linearizability** | The guarantee that every read sees the latest completed write as if all operations happened on one single machine. |
| **CAP / PACELC tradeoff** | The law that distributed systems must trade latency and availability against strict consistency across network links. |

### Evidence Boundaries

- **Boundaries:** Covers linearizability vs weak consistency from MIT 6.5840; read-only leases can reduce leader RTTs only while clock-drift bounds hold.
- **Verification script:** `experiments/run_all.py`
- **Source spans:**
  - raw-material/sources/mit-65840-schedule.html: Linearizability, ZooKeeper, and Spanner
