# Why Splitting Keys Across Replicas Scales Throughput Until One Hot Key Bottlenecks

> **Review status:** `draft_awaiting_meaning_review` | **Claims allowed:** `false`

## Provenance

- **Packet ID:** `course_concept:mit65840-sharding-skew`
- **Kind:** `course_lecture`
- **Source:** `raw-material/sources/mit-65840-schedule.html`
- **SHA-256:** `907861ca7e9d06d8c84051805a28308e391bb069684f166b0d74e07e48ac9e31`
- **Inspection scope:** `selected_sections_read`

## 5-Rung Why-Ladder

1. **What changed:** Horizontal sharding partitions the keyspace into disjoint shards handled by independent consensus groups, with a configuration master coordinating live shard migrations.
2. **Why it helps:** Adding N independent shard groups multiplies aggregate storage and write throughput by N because disjoint keys never wait on each other's consensus log.
3. **Why that matters (`waiting_or_movement` limit):** A single Raft group is strictly capped by one leader's CPU and network link; scaling beyond one machine requires partitioning state across parallel groups.
4. **Simple picture:** Opening twenty grocery checkout lanes split alphabetically by last name—throughput jumps twentyfold until a busload of Smiths all pile into the S lane.
5. **Disproof test:** If 80% of live traffic hits one single celebrity key, adding 100 more shards gives zero throughput gain because all 80% still serialize on that single shard's leader.

## MML Layer 1 — Everyday Words First

- **Everyday words:** `lane`, `split`, `idle`, `wait`, `crowded`
- **Question & purpose:** How can a storage system handle ten times more traffic than one server can process, and when does adding more servers stop helping?
- **Plain answer:** One server lane hits a hard speed ceiling no matter how well you tune it. Splitting records by name across ten independent lanes lets ten groups work at once with no shared wait. However, if almost every customer asks for the exact same popular item, one crowded lane bottlenecks while nine lanes sit idle.
- **Answer-changing condition:** When one single record is wildly popular, splitting by record name cannot help; you must cache reads or split that hot counter into sub-counters.

## MML Layer 2 — Analogy, Boundary & Transfer

- **Familiar situation:** Splitting stadium entry gates by ticket section speeds up entry tenfold unless every fan tries to enter through Gate A.
- **What the analogy does NOT preserve:** Stadium gates do not migrate sections mid-event, whereas sharded databases must move live key ranges across servers atomically without losing or duplicating writes.
- **Unfamiliar transfer puzzle:** A 64-shard key-value store sits at 5% average CPU, yet checkout latency spikes 20x during a flash sale on one single sneaker SKU. Why didn't 64 shards absorb the load?
- **Same mechanism:** All writes for the single SKU hash to one shard leader; horizontal sharding only scales work that spreads across keys.

### Transfer Rubric

- **Strong:** Identifies single-shard hot-key serialization and recommends read caching or splitting the hot inventory counter into sub-shards.
- **Partial:** Notes one shard is overloaded without proposing how to split or cache a single hot key.
- **Misconception:** Assumes doubling the cluster to 128 shards will cut hot-key latency in half.

## MML Layer 3 — Precise Terms & Evidence

| Formal term | Everyday anchor |
|---|---|
| **Horizontal sharding** | Partitioning disjoint key ranges across independent replica groups to scale throughput linearly. |
| **Hot-key skew** | Traffic concentration on one key that serializes on a single shard leader regardless of cluster size. |

### Evidence Boundaries

- **Boundaries:** Covers key-range sharding from MIT 6.5840; cross-shard transactions reintroduce 2PC coordination overhead.
- **Verification script:** `none`
- **Source spans:**
  - raw-material/sources/mit-65840-schedule.html: Sharded KV lab and dynamic shard reconfiguration
