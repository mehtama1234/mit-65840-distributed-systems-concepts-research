# Why Splitting Keys Across Replicas Scales Throughput Until One Hot Key Bottlenecks — Clean Companion Writeup

> **Domain:** `mit-65840-distributed-systems-concepts-research` · **Fundamental Limit:** `waiting_or_movement` · **Status:** `draft_awaiting_meaning_review`

## 1. Plain-Language Takeaway
**Puzzle:** How can a storage system handle ten times more traffic than one server can process, and when does adding more servers stop helping?

One server lane hits a hard speed ceiling no matter how well you tune it. Splitting records by name across ten independent lanes lets ten groups work at once with no shared wait. However, if almost every customer asks for the exact same popular item, one crowded lane bottlenecks while nine lanes sit idle.

## 2. 5-Rung Why-Ladder
1. **What changed:** Horizontal sharding partitions the keyspace into disjoint shards handled by independent consensus groups, with a configuration master coordinating live shard migrations.
2. **Why it helps:** Adding N independent shard groups multiplies aggregate storage and write throughput by N because disjoint keys never wait on each other's consensus log.
3. **Why that matters:** A single Raft group is strictly capped by one leader's CPU and network link; scaling beyond one machine requires partitioning state across parallel groups.
4. **Simple picture:** Opening twenty grocery checkout lanes split alphabetically by last name—throughput jumps twentyfold until a busload of Smiths all pile into the S lane.
5. **What would disprove it:** If 80% of live traffic hits one single celebrity key, adding 100 more shards gives zero throughput gain because all 80% still serialize on that single shard's leader.

## 3. Analogy & Where It Breaks
- **Familiar example:** Splitting stadium entry gates by ticket section speeds up entry tenfold unless every fan tries to enter through Gate A.
- **Where it breaks:** Stadium gates do not migrate sections mid-event, whereas sharded databases must move live key ranges across servers atomically without losing or duplicating writes.

## 4. Active-Recall Transfer Check
- **Scenario:** A 64-shard key-value store sits at 5% average CPU, yet checkout latency spikes 20x during a flash sale on one single sneaker SKU. Why didn't 64 shards absorb the load?
- **Question:** *Why did adding shards fail to absorb the flash sale, and how do you fix a single hot inventory counter?*
- **Strong answer:** Identifies single-shard hot-key serialization and recommends read caching or splitting the hot inventory counter into sub-shards.
- **Common misconception:** Assumes doubling the cluster to 128 shards will cut hot-key latency in half.
