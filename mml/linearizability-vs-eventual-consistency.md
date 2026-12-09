# Why Strong Global Ordering Always Costs Network Round-Trip Waiting

> **Status:** `draft_awaiting_meaning_review` · `claims_allowed: false` · **Everyday words:** local, fresh, wait, copy, wire

## Layer 1 — Everyday Puzzle & Plain Answer
**Puzzle:** Why can't a global database be both instant at every local office and always 100% up to date everywhere at once?

Signals take real time to cross a wire between distant cities. Answering immediately from a local copy skips the wait, but risks handing out stale data written seconds ago across the ocean. Guaranteeing a fresh global answer forces you to wait for a wire check with the master group. For data that never changes once written, any local copy is always fresh with zero wire wait.

## 5-Rung Why-Ladder (Fundamental Limit: `waiting_or_movement`)
1. **What changed:** Linearizable systems route reads and writes through a consensus leader or quorum check so every operation appears to take effect at one atomic instant in real time.
2. **Why it helps:** Applications can reason as if they are talking to one single up-to-date machine, preventing stale reads that violate invariants like double-spending or lock ownership.
3. **Why that matters:** The speed of light across data centers sets a hard minimum wait time for cross-region coordination, forcing a fundamental tradeoff between fresh global truth and local read speed.
4. **Simple picture:** Checking the one master whiteboard in headquarters before selling the last concert ticket (slow phone call, never oversells) versus reading a local photocopy on your desk (instant, might sell the same seat twice).
5. **What would disprove it:** If a follower serves reads straight from its local memory without checking the leader's lease or quorum, it returns stale data whenever a partition isolates it from a newer leader.

## Layer 2 — Familiar Example, Break Point & Transfer Check
- **Familiar situation:** Calling the main box office to verify the last front-row seat is still free versus trusting yesterday's printed seating chart.
- **Where the analogy breaks:** Physical seats are easy to reconcile manually, whereas concurrent software locks and bank balances break silently if two callers read stale state.
- **Boundary / counterexample:** Immutable content-addressed data never goes stale, and read leases can skip quorum RTTs only while bounded clock-drift guarantees hold.
- **Transfer puzzle:** A social network stores user password resets and 'like' counts in two separate services. *Which service needs linearizable reads, which can safely serve fast local copies, and why?*
  - *Strong answer:* Assigns linearizable coordination to password resets (security invariant) and local/eventual reads to like counts (latency priority), citing network round-trip cost.
  - *Common misconception:* Thinks better networking software can make cross-ocean strongly consistent reads as fast as local RAM.

## Layer 3 — Technical Names & Provenance
- **Technical names:** **Linearizability** (every read sees the freshest completed write as if on one machine), **PACELC tradeoff** (the law trading local speed against global freshness across wires)
- **Source:** `raw-material/sources/mit-65840-schedule.html` (SHA-256: `907861ca7e9d06d8…`)
- **What proof does not establish:** Does not mean weak consistency is always wrong; many read-heavy counters intentionally trade freshness for low latency.
