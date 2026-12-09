# Deep Survey: MapReduce Fault-Tolerant Batch Re-Execution

- **Domain:** `mit-65840-distributed-systems-concepts-research`
- **Primary Source:** `raw-material/sources/mit-65840-schedule.html` (SHA-256: `907861ca7e9d06d8c84051805a28308e391bb069684f166b0d74e07e48ac9e31`, `selected_sections_read`)
- **Supporting Prior Pass:** `analysis/why-ladder/mapreduce-fault-tolerant-batch-reexecution.json`

## 1. Source-Pinned Problem Statement
MIT 6.5840 (Lecture 1, *MapReduce (2004)* and *Lab 1: MapReduce*, in `raw-material/sources/mit-65840-schedule.html`) addresses how large-scale batch computations across thousands of commodity machines survive frequent hardware crashes and slow straggler workers without manual intervention or data corruption.

## 2. Mechanism & Determinism Boundary
- **Stateless task decomposition:** A job is split into independent Map and Reduce tasks. Each worker reads immutable input splits and writes intermediate or final output to a private temporary file.
- **Atomic output commit:** Only when a task finishes cleanly does the coordinator (or worker) atomically rename the temporary output file to its final name, preventing partial crashed outputs from ever becoming visible.
- **Cheap re-execution & backup tasks:** Because tasks are deterministic and side-effect-free, any crashed worker's task—or any slow straggler near job completion—can be speculatively re-executed on another machine, keeping whichever finishes first.
- **Side-effect failure boundary:** If a Map or Reduce function mutates external shared state (such as an external database) instead of writing pure temporary files, speculative re-execution produces duplicate writes and corrupts state.

## 3. Fundamental Limit & Evidence Boundaries
- **Fundamental Limit:** `feedback_or_delay` — isolates failure and tail-latency delays via idempotent, atomically committed task retries.
- **Reversal Condition:** Non-deterministic or side-effecting user functions break safe re-execution under crashes or speculative backup runs.
- **Scope Boundary:** Covers batch fault tolerance from MIT 6.5840 Lecture 1 / Lab 1; iterative in-memory workloads pay high disk-shuffle overhead under classic MapReduce.
