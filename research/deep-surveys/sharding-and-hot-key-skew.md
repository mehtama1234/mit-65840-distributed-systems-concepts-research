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
