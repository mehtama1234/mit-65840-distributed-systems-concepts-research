# mit-65840-distributed-systems-concepts-research — Why Splitting Keys Across Replicas Scales Throughput Until One Hot Key Bottlenecks

# Deep Survey: Sharding and Hot-Key Skew

- **Domain:** `mit-65840-distributed-systems-concepts-research`
- **Primary Source:** `raw-material/sources/mit-65840-schedule.html` (SHA-256: `907861ca7e9d06d8c84051805a28308e391bb069684f166b0d74e07e48ac9e31`, `selected_sections_read`)
- **Supporting Prior Pass:** `analysis/why-ladder/sharding-and-hot-key-skew.json`

## 1. Source-Pinned Problem Statement
MIT 6.5840 (*Lab 5: Sharded KV*, Parts 5A–5D, in `raw-material/sources/mit-65840-schedule.html`) examines how a linearizable key-value service scales beyond the CPU, memory, and network ceiling of a single Raft replica group—and where horizontal sharding stops scaling.

## 2. Mechanism & Skew Crossover
- **Independent shard groups:** The keyspace is partitioned into disjoint shards, each replicated by its own independent Raft consensus group. A fault-tolerant shard controller manages configuration changes and live shard migrations.
- **Linear scaling under uniform load:** Because disjoint keys never share a Raft log, adding $N$ independent shard groups multiplies aggregate storage and write throughput by $N$.
- **Hot-key serialization limit:** When a high fraction $p$ of requests targets a single hot key, all $p$ requests serialize through that single shard's Raft leader. By Amdahl-style bottlenecking, cluster throughput is capped at $1 / p$ times a single shard's capacity regardless of how many shards $N$ are added.

## 3. Fundamental Limit & Evidence Boundaries
- **Fundamental Limit:** `waiting_or_movement` — removes single-leader consensus serialization across disjoint keys, until single-key skew forces all traffic back through one leader.
- **Reversal Condition:** Under heavy hot-key skew ($p \gg 1/N$), adding more shards yields near-zero throughput gain unless the hot key is cached (for reads) or split into sub-keys/sub-counters.
- **Scope Boundary:** Covers single-key operations in key-range sharded KV stores; multi-key cross-shard transactions reintroduce distributed coordination (e.g., 2PC) overhead.

---

# Why Splitting Keys Across Replicas Scales Throughput Until One Hot Key Bottlenecks

> **Status:** `draft_awaiting_meaning_review` · `claims_allowed: false` · **Everyday words:** lane, split, idle, wait, crowded

## Layer 1 — Everyday Puzzle & Plain Answer
**Puzzle:** How can a storage system handle ten times more traffic than one server can process, and when does adding more servers stop helping?

One server lane hits a hard speed ceiling no matter how well you tune it. Splitting records by name across ten independent lanes lets ten groups work at once with no shared wait. However, if almost every customer asks for the exact same popular item, one crowded lane bottlenecks while nine lanes sit idle.

## 5-Rung Why-Ladder (Fundamental Limit: `waiting_or_movement`)
1. **What changed:** Horizontal sharding partitions the keyspace into disjoint shards handled by independent consensus groups, with a configuration master coordinating live shard migrations.
2. **Why it helps:** Adding N independent shard groups multiplies aggregate storage and write throughput by N because disjoint keys never wait on each other's consensus log.
3. **Why that matters:** A single Raft group is strictly capped by one leader's CPU and network link; scaling beyond one machine requires partitioning state across parallel groups.
4. **Simple picture:** Opening twenty grocery checkout lanes split alphabetically by last name—throughput jumps twentyfold until a busload of Smiths all pile into the S lane.
5. **What would disprove it:** If 80% of live traffic hits one single celebrity key, adding 100 more shards gives zero throughput gain because all 80% still serialize on that single shard's leader.

## Layer 2 — Familiar Example, Break Point & Transfer Check
- **Familiar situation:** Splitting stadium entry gates by ticket section speeds up entry tenfold unless every fan tries to enter through Gate A.
- **Where the analogy breaks:** Stadium gates do not migrate sections mid-event, whereas sharded databases must move live key ranges across servers atomically without losing or duplicating writes.
- **Boundary / counterexample:** When hot-key fraction p dominates traffic, adding more shards yields near-zero speedup; caching reads or splitting the hot key into sub-shards is required.
- **Transfer puzzle:** A 64-shard key-value store sits at 5% average CPU, yet checkout latency spikes 20x during a flash sale on one single sneaker SKU. Why didn't 64 shards absorb the load? *Why did adding shards fail to absorb the flash sale, and how do you fix a single hot inventory counter?*
  - *Strong answer:* Identifies single-shard hot-key serialization and recommends read caching or splitting the hot inventory counter into sub-shards.
  - *Common misconception:* Assumes doubling the cluster to 128 shards will cut hot-key latency in half.

## Layer 3 — Technical Names & Provenance
- **Technical names:** **Horizontal sharding** (partitioning disjoint key ranges across independent replica groups to scale throughput linearly), **Hot-key skew** (traffic concentration on one key that serializes on a single shard leader regardless of cluster size)
- **Source:** `raw-material/sources/mit-65840-schedule.html` (SHA-256: `907861ca7e9d06d8…`)
- **What proof does not establish:** Covers key-range sharding from MIT 6.5840 Lab 5; cross-shard transactions reintroduce 2PC coordination overhead.
