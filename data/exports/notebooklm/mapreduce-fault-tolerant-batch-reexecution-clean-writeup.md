# Why Pure Stateless Workers Turn Server Crashes Into Cheap Retries — Clean Companion Writeup

> **Domain:** `mit-65840-distributed-systems-concepts-research` · **Fundamental Limit:** `feedback_or_delay` · **Status:** `draft_awaiting_meaning_review`

## 1. Plain-Language Takeaway
**Puzzle:** How can a thousand-machine batch job finish cleanly when several machines crash every hour?

Break the giant job into small pieces where each worker reads fixed input and writes to a private temporary file. Only when a piece finishes cleanly does its file appear in the final folder. If a machine suffers a crash or runs too slow, another worker can safely redo that exact piece without corrupting the result.

## 2. 5-Rung Why-Ladder
1. **What changed:** MapReduce decomposes huge batch jobs into deterministic, side-effect-free Map and Reduce tasks whose outputs are atomically renamed only upon completion.
2. **Why it helps:** Because workers hold no irreplaceable mutable state, a crashed or slow straggler worker can be re-executed on any healthy machine without corrupting final outputs.
3. **Why that matters:** Across thousands of commodity machines, hardware failures and slow stragglers happen every hour; manual recovery cannot scale.
4. **Simple picture:** Handing out photocopied chapters of a book to fifty proofreaders who only submit finished sealed envelopes—if one proofreader gets sick, you hand a fresh copy of that chapter to someone else.
5. **What would disprove it:** If a Map function mutates an external shared database mid-task instead of producing pure deterministic output files, re-running a slow straggler corrupts the database with duplicate writes.

## 3. Analogy & Where It Breaks
- **Familiar example:** Assigning separate tax forms to accountants where each finished form is only filed once complete, so a sick day only means reassigning one unfinished folder.
- **Where it breaks:** MapReduce also schedules a shuffle phase across the network between Map and Reduce, which becomes the dominant bottleneck when intermediate data is huge.

## 4. Active-Recall Transfer Check
- **Scenario:** A 500-GPU data-filtering job stalls at 99% complete for 40 minutes because one flaky machine is running 10x slower than the rest. How does speculative re-execution fix this safely?
- **Question:** *Why can you launch a backup worker for the last 1% without corrupting the dataset, and what coding mistake would break this?*
- **Strong answer:** Uses speculative backup execution for the straggler and verifies tasks are deterministic/side-effect-free with atomic rename commit.
- **Common misconception:** Thinks killing a slow worker always loses all work done by the other 499 machines.
