# mit-65840-distributed-systems-concepts-research — Why Pure Stateless Workers Turn Server Crashes Into Cheap Retries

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

---

# Why Pure Stateless Workers Turn Server Crashes Into Cheap Retries

> **Status:** `draft_awaiting_meaning_review` · `claims_allowed: false` · **Everyday words:** piece, clean, crash, redo, slow

## Layer 1 — Everyday Puzzle & Plain Answer
**Puzzle:** How can a thousand-machine batch job finish cleanly when several machines crash every hour?

Break the giant job into small pieces where each worker reads fixed input and writes to a private temporary file. Only when a piece finishes cleanly does its file appear in the final folder. If a machine suffers a crash or runs too slow, another worker can safely redo that exact piece without corrupting the result.

## 5-Rung Why-Ladder (Fundamental Limit: `feedback_or_delay`)
1. **What changed:** MapReduce decomposes huge batch jobs into deterministic, side-effect-free Map and Reduce tasks whose outputs are atomically renamed only upon completion.
2. **Why it helps:** Because workers hold no irreplaceable mutable state, a crashed or slow straggler worker can be re-executed on any healthy machine without corrupting final outputs.
3. **Why that matters:** Across thousands of commodity machines, hardware failures and slow stragglers happen every hour; manual recovery cannot scale.
4. **Simple picture:** Handing out photocopied chapters of a book to fifty proofreaders who only submit finished sealed envelopes—if one proofreader gets sick, you hand a fresh copy of that chapter to someone else.
5. **What would disprove it:** If a Map function mutates an external shared database mid-task instead of producing pure deterministic output files, re-running a slow straggler corrupts the database with duplicate writes.

## Layer 2 — Familiar Example, Break Point & Transfer Check
- **Familiar situation:** Assigning separate tax forms to accountants where each finished form is only filed once complete, so a sick day only means reassigning one unfinished folder.
- **Where the analogy breaks:** MapReduce also schedules a shuffle phase across the network between Map and Reduce, which becomes the dominant bottleneck when intermediate data is huge.
- **Boundary / counterexample:** When tasks perform non-idempotent external side effects, speculative backup execution causes duplicate writes and corrupts downstream state.
- **Transfer puzzle:** A 500-GPU data-filtering job stalls at 99% complete for 40 minutes because one flaky machine is running 10x slower than the rest. How does speculative re-execution fix this safely? *Why can you launch a backup worker for the last 1% without corrupting the dataset, and what coding mistake would break this?*
  - *Strong answer:* Uses speculative backup execution for the straggler and verifies tasks are deterministic/side-effect-free with atomic rename commit.
  - *Common misconception:* Thinks killing a slow worker always loses all work done by the other 499 machines.

## Layer 3 — Technical Names & Provenance
- **Technical names:** **Speculative execution (backup tasks)** (running duplicate copies of slow tail tasks near job completion and accepting the first clean finish), **Atomic output commit** (making a task's output visible via a single atomic rename so partial crashed outputs never leak)
- **Source:** `raw-material/sources/mit-65840-schedule.html` (SHA-256: `907861ca7e9d06d8…`)
- **What proof does not establish:** Covers batch fault tolerance from MIT 6.5840 Lecture 1; iterative in-memory workloads pay high disk-shuffle overhead under classic MapReduce.
