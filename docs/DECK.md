# Six Mechanisms Explain Why Distributed Systems Stay Correct Under Failure and Delay

- **review_status:** `draft_awaiting_meaning_review`
- **claims_allowed:** `false`
- **Primary Source:** `raw-material/sources/mit-65840-schedule.html` (SHA-256: `907861ca7e9d06d8c84051805a28308e391bb069684f166b0d74e07e48ac9e31`, `inspection_scope: selected_sections_read`)
- **Evidence Base:** `research/deep-surveys/*.md` and `data/exports/lab-verification-results.json`

**Why do distributed clusters fail or stall in predictable ways when messages drop, clocks drift, coordinators crash, or one key draws heavy traffic?**

---

## Slide 1: Three Limits Govern Every Distributed Design
- **Missing information (`information`):** Network silence never tells a node whether a peer crashed or is still running elsewhere.
- **Travel and queue time (`waiting_or_movement`):** Signal speed across regions and single-leader queues cap freshness and throughput.
- **Delayed feedback (`feedback_or_delay`):** Waiting for a coordinator decision or a slow worker stalls progress unless attempts are isolated.

---

## Slide 2: Strict Majority Quorums Stop Split-Brain
- **Survey:** `research/deep-surveys/raft-majority-quorum-split-brain.md` (`LEC 6`, `LEC 7`, `Lab 3`, `Lab 4`)
- **Rule:** Raft requires `> N/2` votes to elect a leader or commit a log entry, so any two majorities share at least one node.
- **Lab 01 (`labs/lab01_raft_majority_quorum_split_brain.py`):**
  - `15` partitions checked (`N=5`): `0` split-brain cases with majority quorum vs `10` with a `2`-of-`5` quorum.
  - `N=4` (`2`-vs-`2` split): `0` active sides; writes pause safely rather than diverge.
- **Boundary:** Assumes crash-stop faults (`2f + 1`) and log-up-to-date checks; malicious nodes need `3f + 1`.

---

## Slide 3: Sequence Tables Make Retries Exact-Once
- **Survey:** `research/deep-surveys/idempotency-and-duplicate-rpc-detection.md` (`LEC 2`, `Lab 2`, `Lab 4`)
- **Rule:** Clients tag each write with `(client_id, seq_num)`; the server stores applied sequence numbers and saved replies.
- **Lab 02 (`labs/lab02_idempotency_and_duplicate_rpc_detection.py`):**
  - `200` expected operations with `124` network retries.
  - Naive retries reach `259`; deduplication records `59` cache hits and holds exact state at `200`.
- **Boundary:** Server table loss on reboot breaks safety; one advancing sequence number per session allows cleanup.

---

## Slide 4: Fresh Global Reads Must Pay Network Travel Time
- **Survey:** `research/deep-surveys/linearizability-vs-eventual-consistency.md` (`LEC 8`, `LEC 9`, `LEC 12`)
- **Rule:** Linearizable reads check a leader, quorum, or bounded-clock lease; local reads skip that wait and risk old state.
- **Lab 03 (`labs/lab03_linearizability_vs_eventual_consistency.py`):**
  - `500` cross-region reads: local reads average `0.5` ms with `321` stale reads.
  - Linearizable reads return `0` stale reads at `70.0` ms average latency.
- **Boundary:** Immutable data needs zero coordination; leader leases rely on bounded clock drift.

---

## Slide 5: Two-Phase Commit Trades Availability for Atomicity
- **Survey:** `research/deep-surveys/two-phase-commit-blocking-limit.md` (`LEC 11`, `LEC 12`)
- **Rule:** Phase 1 durably locks and votes YES/NO; Phase 2 commits only if all shards voted YES.
- **Lab 04 (`labs/lab04_two_phase_commit_blocking_limit.py`):**
  - `100` transactions: naive one-phase writes suffer `23` partial commits; 2PC suffers `0`.
  - Single-coordinator crash leaves `6` transactions blocked; Raft-replicated coordinator leaves `0` blocked.
- **Boundary:** Classic single-coordinator 2PC blocks on coordinator loss; Spanner avoids this by replicating both coordinator and shards.

---

## Slide 6: Atomic Renames Make Straggler Re-Execution Safe
- **Survey:** `research/deep-surveys/mapreduce-fault-tolerant-batch-reexecution.md` (`LEC 1`, `Lab 1`)
- **Rule:** Deterministic tasks read immutable splits, write private temp files, and publish via atomic rename.
- **Lab 05 (`labs/lab05_mapreduce_fault_tolerant_batch_reexecution.py`):**
  - Backup re-execution cuts job time from `10.0`s to `2.2`s (`4.55x` speedup) with `0` duplicate writes.
  - Impure external side effects fail cleanliness with `1` duplicate write.
- **Boundary:** Non-deterministic or external-mutating user code breaks safe re-execution.

---

## Slide 7: Hot-Key Skew Caps Horizontal Sharding
- **Survey:** `research/deep-surveys/sharding-and-hot-key-skew.md` (`Lab 5`)
- **Rule:** Disjoint shards with independent Raft groups scale linearly until one hot key serializes `p` of traffic through one leader.
- **Lab 06 (`labs/lab06_sharding_and_hot_key_skew.py`):**
  - Uniform (`p = 0.0`): doubling `64` to `128` shards scales `64,000.0` to `128,000.0` RPS (`2.0x`).
  - Skewed (`p = 0.25`): doubling yields `3,820.9` to `3,908.4` RPS (`1.023x`); at `p = 0.80`, `1.002x`.
- **Boundary:** Beyond `p = 0.25`, adding shards stalls unless reads are cached or the hot key is split.
