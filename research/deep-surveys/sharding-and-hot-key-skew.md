# Horizontal Sharding Scales Linearly Until One Hot Key Serializes Traffic Through a Single Leader

- **review_status:** `draft_awaiting_meaning_review`
- **claims_allowed:** `false`
- **Course:** MIT 6.5840 — Distributed Systems Engineering
- **Primary Source:** `raw-material/sources/mit-65840-schedule.html` (SHA-256: `907861ca7e9d06d8c84051805a28308e391bb069684f166b0d74e07e48ac9e31`, `inspection_scope: selected_sections_read` — `Lab 5: Sharded key-value`)
- **Concept Note:** `analysis/why-ladder/sharding-and-hot-key-skew.json` (`id: course_concept:mit65840-sharding-hot-key`, `fundamental_limit: waiting_or_movement`)
- **Verification Lab:** `labs/lab06_sharding_and_hot_key_skew.py`

**Why does doubling the number of storage shards double total throughput on even traffic yet barely move the needle when one key draws a quarter of all requests?**

## 1. How the Mechanism Works (Plain-Language Breakdown)
MIT 6.5840 (*Lab 5: Sharded key-value*, Parts 5A–5D, in `raw-material/sources/mit-65840-schedule.html`) examines how a linearizable key-value service grows beyond the CPU, memory, and network ceiling of a single Raft replica group—and where adding more shards stops helping.

1. **What changed:** The keyspace is split into disjoint shards, each replicated by its own independent Raft consensus group, while a fault-tolerant shard controller manages configuration changes and live shard moves.
2. **Why it helps:** Because disjoint keys never share a Raft log, adding `N` independent shard groups multiplies aggregate storage and write throughput by `N` when requests spread evenly across keys.
3. **Why that matters (`waiting_or_movement`):** When a large fraction `p` of requests hits a single hot key, every one of those `p` requests must wait in line at that one shard's Raft leader. Total cluster throughput hits a hard ceiling of `1 / p` times a single shard's capacity no matter how many shards `N` are added.
4. **Concrete example:** Opening 64 checkout lanes doubles store capacity to 128 lanes when shoppers spread out evenly, but if 25% of shoppers all need the single manager's key at Lane 1, adding 64 more empty lanes leaves the store stuck behind Lane 1.
5. **Disproof test:** Once hot-key fraction `p` reaches `0.25`, doubling from `64` shards to `128` shards yields less than a `1.05x` throughput gain unless the hot key is cached for reads or split into sub-keys.

## 2. Fundamental Limit & Evidence Boundaries
- **Fundamental Limit:** `waiting_or_movement` — removes single-leader consensus serialization across disjoint keys, until single-key skew forces traffic back through one leader.
- **Reversal Condition:** Under heavy hot-key skew (`p >> 1/N`), adding shards yields near-zero throughput gain unless the hot key is cached (for reads) or split into sub-keys or sub-counters.
- **Scope Boundary:** Covers single-key operations in key-range sharded key-value stores; multi-key cross-shard transactions reintroduce distributed coordination (such as Two-Phase Commit) overhead.

## 3. Deterministic Verification
- **Lab:** `labs/lab06_sharding_and_hot_key_skew.py` sweeps hot-key fraction `p` from `0.0` to `0.8` across `64` and `128` shards.
- **Verified Results:** Uniform load (`p = 0.0`) scales from `64,000.0` RPS on `64` shards to `128,000.0` RPS on `128` shards (`2.0x`), whereas at `p = 0.25` throughput moves only from `3,820.9` to `3,908.4` RPS (`1.023x`), and at `p = 0.80` from `1,245.1` to `1,247.6` RPS (`1.002x`).
