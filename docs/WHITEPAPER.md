# Distributed Systems Trade Safety, Wait Time, and Scaling Against Three Physical Limits

- **review_status:** `draft_awaiting_meaning_review`
- **claims_allowed:** `false`
- **Primary Source:** `raw-material/sources/mit-65840-schedule.html` (SHA-256: `907861ca7e9d06d8c84051805a28308e391bb069684f166b0d74e07e48ac9e31`, `inspection_scope: selected_sections_read`)
- **Evidence Base:** Verified source analyses in `research/deep-surveys/*.md` and deterministic cluster simulations in `data/exports/lab-verification-results.json`

**Why do distributed systems keep running into the same hard ceilings—silence on the wire, travel time across regions, and waiting on a single decision-maker—no matter how many machines we add?**

## Three Physical Ceilings Behind Every Cluster Failure
Across MIT 6.5840 (*Distributed Systems Engineering*), six core mechanisms govern how clusters survive crashes, preserve exact state, serve fresh reads, commit across shards, recover batch jobs, and scale storage. Every mechanism resolves a specific physical or logical constraint—**missing information**, **signal travel and waiting time**, or **delayed coordinator feedback**—and every mechanism stops working when its boundary condition is violated.

| Concept | Fundamental Limit | Core Mechanism | Verified Lab Outcome (`data/exports/lab-verification-results.json`) |
| --- | --- | --- | --- |
| Raft Majority Quorum | `information` | Require `> N/2` votes to elect leaders and commit entries | `0` split-brain partitions in `15` checks (`N=5`), vs `10` with a `2`-of-`5` quorum |
| RPC Idempotency | `information` | Record `(client_id, seq_num)` and saved replies on the server | `200` exact state balance (`59` cache hits across `124` retries), vs `259` under naive retries |
| Linearizability vs Local Reads | `waiting_or_movement` | Route fresh reads through a leader, quorum, or clock lease | `0` stale reads at `70.0` ms avg, vs `321` stale reads out of `500` at `0.5` ms local |
| Two-Phase Commit (2PC) | `feedback_or_delay` | Separate durable Phase 1 prepare votes from Phase 2 commit | `0` partial commits (`23` in 1PC); `6` blocked txns on single coordinator vs `0` replicated |
| MapReduce Re-Execution | `feedback_or_delay` | Run pure tasks into private temp files and commit via atomic rename | `4.55x` straggler speedup (`10.0`s to `2.2`s) with `0` duplicate writes when pure |
| Sharding & Hot-Key Skew | `waiting_or_movement` | Split keys across independent Raft groups via a shard controller | `2.0x` scaling (`64,000` to `128,000` RPS) uniform, vs `1.023x` at `p = 0.25` skew |

## 1. Missing Information: Quorum Overlap and Server-Side Memory
When a machine stops replying over a network, the sender cannot tell whether the peer crashed, slowed down, or lost its return packet. Local silence carries zero information.

- **Split-brain prevention (`research/deep-surveys/raft-majority-quorum-split-brain.md`):** Raft requires a strict majority (`> N/2`) to elect a leader or commit a log entry. Because any two strict majorities share at least one node, two disconnected halves can never elect rival leaders in the same term. In `labs/lab01_raft_majority_quorum_split_brain.py`, checking all `15` non-trivial partitions of a 5-node cluster yields `0` split-brain cases under majority quorum, compared to `10` split-brain cases under a `2`-of-`5` quorum; a `2`-vs-`2` split of a 4-node cluster yields `0` active sides. This safety boundary assumes crash-stop failures (`2f + 1` nodes for `f` crashes) plus Raft's log-up-to-date check; malicious nodes require `3f + 1` replicas.
- **Exact-once RPC updates (`research/deep-surveys/idempotency-and-duplicate-rpc-detection.md`):** A client that times out waiting for a reply cannot tell whether the request was lost or already executed. Attaching `(client_id, seq_num)` to every mutating call lets the server store applied sequence numbers and return saved replies on retries. In `labs/lab02_idempotency_and_duplicate_rpc_detection.py`, `200` expected operations with `124` network retries inflate to `259` under naive retries, while server-side deduplication logs `59` cache hits and preserves `200`. Losing the table across a reboot breaks safety; advancing one sequence number per session bounds table growth.

## 2. Signal Travel and Waiting Time: Freshness vs. Hot-Key Serialization
Physical distance and single-leader queues impose hard floors on read latency and write throughput.

- **Linearizable reads vs. local speed (`research/deep-surveys/linearizability-vs-eventual-consistency.md`):** Reading from an uncoordinated local replica is fast because no message crosses the network, but it risks returning old data after a write elsewhere. Guaranteeing real-time order requires contacting a consensus leader, quorum, or bounded-clock lease. In `labs/lab03_linearizability_vs_eventual_consistency.py` across `500` cross-region reads, uncoordinated local reads average `0.5` ms with `321` stale reads, while linearizable reads return `0` stale reads at `70.0` ms average latency. Immutable data needs no wait, and leader leases avoid quorum round trips only while clock-drift bounds hold.
- **Sharding and the hot-key wall (`research/deep-surveys/sharding-and-hot-key-skew.md`):** Splitting disjoint keys across independent Raft groups removes the single-leader queue and scales storage and write throughput linearly under even traffic. Once a single hot key draws fraction `p` of all requests, those requests serialize through one shard's Raft leader and cap cluster throughput at `1 / p` times one shard's capacity. In `labs/lab06_sharding_and_hot_key_skew.py`, doubling from `64` to `128` shards doubles throughput from `64,000.0` to `128,000.0` RPS (`2.0x`) under uniform load (`p = 0.0`), but at `p = 0.25` gain collapses to `1.023x` (`3,820.9` to `3,908.4` RPS) and at `p = 0.80` to `1.002x` (`1,245.1` to `1,247.6` RPS).

## 3. Delayed Feedback: Coordinator Blocking and Safe Task Re-Execution
When work spans multiple machines, participants waiting on a decision or slowed by a straggler create blocking delays unless isolation boundaries are explicit.

- **Two-Phase Commit blocking (`research/deep-surveys/two-phase-commit-blocking-limit.md`):** Separating durable Phase 1 prepare votes from Phase 2 commit broadcasts eliminates partial multi-shard writes (`0` partial commits out of `100` transactions in `labs/lab04_two_phase_commit_blocking_limit.py`, versus `23` in naive one-phase writes). However, once a participant votes YES, it must hold locks and wait if a single coordinator crashes (`6` blocked transactions). Replicating the coordinator with Raft removes that blocking (`0` blocked transactions).
- **Stateless batch re-execution (`research/deep-surveys/mapreduce-fault-tolerant-batch-reexecution.md`):** Splitting a batch job into deterministic Map and Reduce tasks that write to private temporary files and publish via atomic rename makes crash recovery and backup straggler runs safe. In `labs/lab05_mapreduce_fault_tolerant_batch_reexecution.py`, backup re-execution cuts job time from `10.0`s to `2.2`s (`4.55x` speedup) with `0` duplicate writes under atomic commit, whereas impure external writes cause `1` duplicate write and corrupt the result.

## 4. Verification Reproducibility
All six deterministic simulations execute without GPUs via `python3 labs/run_all_labs.py` and write machine-readable metrics to `data/exports/lab-verification-results.json`.
