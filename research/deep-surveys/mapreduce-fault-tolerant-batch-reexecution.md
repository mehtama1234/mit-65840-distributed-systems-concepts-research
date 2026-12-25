# Stateless Tasks and Atomic Renames Make Crash Recovery and Straggler Re-Execution Safe

- **review_status:** `draft_awaiting_meaning_review`
- **claims_allowed:** `false`
- **Domain:** `mit-65840-distributed-systems-concepts-research`
- **Primary Source:** `raw-material/sources/mit-65840-schedule.html` (SHA-256: `907861ca7e9d06d8c84051805a28308e391bb069684f166b0d74e07e48ac9e31`, `inspection_scope: selected_sections_read` — `LEC 1: Introduction, MapReduce`, `Lab 1: MapReduce`)
- **Prior Concept Packet:** `analysis/why-ladder/mapreduce-fault-tolerant-batch-reexecution.json` (`id: course_concept:mit65840-mapreduce-reexecution`, `fundamental_limit: feedback_or_delay`)
- **Verification Lab:** `labs/lab05_mapreduce_fault_tolerant_batch_reexecution.py`

**Why can a batch engine safely run a slow task a second time on another machine without corrupting the final output?**

## 1. Source-Pinned Problem Statement & Why-Ladder Analysis
MIT 6.5840 (Lecture 1, *MapReduce (2004)* and *Lab 1: MapReduce*, in `raw-material/sources/mit-65840-schedule.html`) asks how large batch jobs across thousands of ordinary machines survive frequent hardware crashes and slow straggler workers without manual repair or corrupted results.

1. **What changed:** A batch job is split into independent Map and Reduce tasks. Each worker reads immutable input splits, writes output to a private temporary file, and relies on an atomic rename to publish the final file only upon clean completion.
2. **Why it helps:** Because tasks are deterministic and have no external side effects, any crashed worker's task—or any slow straggler near the end of a job—can be re-run on another machine, keeping whichever copy finishes first.
3. **Why that matters (`feedback_or_delay`):** Isolating each attempt inside a private temporary file prevents partial crashes or duplicate backup runs from leaking half-written bytes into the final output, cutting tail-latency delays without risking corruption.
4. **Concrete example:** Two clerks each fill out a fresh blank form in private, and the office stamps and files only the first completed form into the cabinet while shredding the unfinished or duplicate copy.
5. **Disproof test:** If a Map or Reduce function directly updates an external database instead of writing a pure temporary file, running a backup copy produces duplicate writes and corrupts the database.

## 2. Fundamental Limit & Evidence Boundaries
- **Fundamental Limit:** `feedback_or_delay` — absorbs crash and straggler delays through idempotent, atomically committed task retries.
- **Reversal Condition:** Non-deterministic or side-effecting user functions break safe re-execution under crashes or backup runs.
- **Scope Boundary:** Covers batch fault tolerance from MIT 6.5840 Lecture 1 and Lab 1; iterative in-memory workloads pay high disk-shuffle overhead under classic MapReduce.

## 3. Deterministic Verification
- **Lab:** `labs/lab05_mapreduce_fault_tolerant_batch_reexecution.py` compares job completion time and output cleanliness with and without backup task re-execution.
- **Verified Results:** Backup re-execution cuts straggler job time from `10.0`s to `2.2`s (`4.55x` speedup) with `0` duplicate writes under atomic commit, whereas impure external side effects cause `1` duplicate write and fail cleanliness.
