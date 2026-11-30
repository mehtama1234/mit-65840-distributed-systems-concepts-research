# Why-Ladder & MML First-Principles Briefs

- **Total briefs:** 6
- **Review status:** `draft_awaiting_meaning_review` (6)
- **Fundamental limits:** `information` (2), `waiting_or_movement` (2), `feedback_or_delay` (2)

> Draft briefs remain `draft_awaiting_meaning_review` (`claims_allowed: false`) until a human runs `python3 scripts/why_ladder.py review <packet.json> --decision accept`.

## Flagship (6)

| Topic | Brief | Fundamental Limit | Source | Status |
|---|---|---|---|---|
| Why Unique Request IDs Make Retries Safe Over Unreliable Networks | [idempotency-and-duplicate-rpc-detection.md](idempotency-and-duplicate-rpc-detection.md) | `information` | `raw-material/sources/mit-65840-schedule.html` | `draft_awaiting_meaning_review` |
| Why Strong Global Ordering Always Costs Network Round-Trip Waiting | [linearizability-vs-eventual-consistency.md](linearizability-vs-eventual-consistency.md) | `waiting_or_movement` | `raw-material/sources/mit-65840-schedule.html` | `draft_awaiting_meaning_review` |
| Why Pure Stateless Workers Turn Server Crashes Into Cheap Retries | [mapreduce-fault-tolerant-batch-reexecution.md](mapreduce-fault-tolerant-batch-reexecution.md) | `feedback_or_delay` | `raw-material/sources/mit-65840-schedule.html` | `draft_awaiting_meaning_review` |
| Why Requiring a Majority Quorum Prevents Split-Brain During Network Partitions | [raft-majority-quorum-split-brain.md](raft-majority-quorum-split-brain.md) | `information` | `raw-material/sources/mit-65840-schedule.html` | `draft_awaiting_meaning_review` |
| Why Splitting Keys Across Replicas Scales Throughput Until One Hot Key Bottlenecks | [sharding-and-hot-key-skew.md](sharding-and-hot-key-skew.md) | `waiting_or_movement` | `raw-material/sources/mit-65840-schedule.html` | `draft_awaiting_meaning_review` |
| Why Atomic Multi-Shard Transactions Require a Prepare Vote Before Committing | [two-phase-commit-blocking-limit.md](two-phase-commit-blocking-limit.md) | `feedback_or_delay` | `raw-material/sources/mit-65840-schedule.html` | `draft_awaiting_meaning_review` |
