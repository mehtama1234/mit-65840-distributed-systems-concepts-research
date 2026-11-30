# Why Pure Stateless Workers Turn Server Crashes Into Cheap Retries

> **Review status:** `draft_awaiting_meaning_review` | **Claims allowed:** `false`

## Provenance

- **Packet ID:** `course_concept:mit65840-mapreduce-reexecution`
- **Kind:** `course_lecture`
- **Source:** `raw-material/sources/mit-65840-schedule.html`
- **SHA-256:** `907861ca7e9d06d8c84051805a28308e391bb069684f166b0d74e07e48ac9e31`
- **Inspection scope:** `selected_sections_read`

## 5-Rung Why-Ladder

1. **What changed:** MapReduce decomposes huge batch jobs into deterministic, side-effect-free Map and Reduce tasks whose outputs are atomically renamed only upon completion.
2. **Why it helps:** Because workers hold no irreplaceable mutable state, a crashed or slow straggler worker can be re-executed on any healthy machine without corrupting final outputs.
3. **Why that matters (`feedback_or_delay` limit):** Across thousands of commodity machines, hardware failures and slow stragglers happen every hour; manual recovery cannot scale.
4. **Simple picture:** Handing out photocopied chapters of a book to fifty proofreaders who only submit finished sealed envelopes—if one proofreader gets sick, you hand a fresh copy of that chapter to someone else.
5. **Disproof test:** If a Map function mutates an external shared database mid-task instead of producing pure deterministic output files, re-running a slow straggler corrupts the database with duplicate writes.

## MML Layer 1 — Everyday Words First

- **Everyday words:** `piece`, `clean`, `crash`, `redo`, `slow`
- **Question & purpose:** How can a thousand-machine batch job finish cleanly when several machines crash every hour?
- **Plain answer:** Break the giant job into small pieces where each worker reads fixed input and writes to a private temporary file. Only when a piece finishes cleanly does its file appear in the final folder. If a machine suffers a crash or runs too slow, another worker can safely redo that exact piece without corrupting the result.
- **Answer-changing condition:** If a worker modifies shared outside records while running, redoing a slow piece causes double updates and breaks safety.

## MML Layer 2 — Analogy, Boundary & Transfer

- **Familiar situation:** Assigning separate tax forms to accountants where each finished form is only filed once complete, so a sick day only means reassigning one unfinished folder.
- **What the analogy does NOT preserve:** MapReduce also schedules a shuffle phase across the network between Map and Reduce, which becomes the dominant bottleneck when intermediate data is huge.
- **Unfamiliar transfer puzzle:** A 500-GPU data-filtering job stalls at 99% complete for 40 minutes because one flaky machine is running 10x slower than the rest. How does speculative re-execution fix this safely?
- **Same mechanism:** Pure stateless tasks with atomic output commit allow launching a backup copy of the straggler and keeping whichever finishes first.

### Transfer Rubric

- **Strong:** Uses speculative backup execution for the straggler and verifies tasks are deterministic/side-effect-free with atomic rename commit.
- **Partial:** Suggests restarting the slow worker without mentioning determinism and atomic commit requirements.
- **Misconception:** Thinks killing a slow worker always loses all work done by the other 499 machines.

## MML Layer 3 — Precise Terms & Evidence

| Formal term | Everyday anchor |
|---|---|
| **Speculative execution (backup tasks)** | Running duplicate copies of slow tail tasks near job completion and accepting the first clean finish. |
| **Atomic output commit** | Making a task's output visible via a single atomic rename so partial crashed outputs never leak. |

### Evidence Boundaries

- **Boundaries:** Covers batch fault tolerance from MIT 6.5840 Lecture 1; iterative in-memory workloads pay high disk-shuffle overhead under classic MapReduce.
- **Verification script:** `none`
- **Source spans:**
  - raw-material/sources/mit-65840-schedule.html: Lecture 1 Introduction and MapReduce
