# Deep Survey: Idempotency & Duplicate RPC Detection

## Provenance & Inspection Scope
- **Primary Source:** `raw-material/sources/mit-65840-schedule.html` (SHA-256: `907861ca7e9d06d8c84051805a28308e391bb069684f166b0d74e07e48ac9e31`, `selected_sections_read`: `LEC 2 (fk): RPC and Threads`, `Lab 2: Key/Value server`, `Lab 4: KV Raft`).
- **Prior Concept Packet:** `analysis/why-ladder/idempotency-and-duplicate-rpc-detection.json` (`id: course_concept:mit65840-rpc-idempotency`, `fundamental_limit: information`).

## 1. Core Mechanism & Why-Ladder Analysis
Over an unreliable network, a client that times out waiting for an RPC reply cannot distinguish between two states: (a) the request was dropped before reaching the server, or (b) the server executed the request and the reply was dropped on the return path.

1. **What changed:** Clients attach a unique `(client_id, seq_num)` pair to every mutating RPC, and the server records applied sequence numbers alongside their return values in a deduplication table before executing.
2. **Why it helps:** When a client retries after a timeout, the server checks the deduplication table. If `seq_num` was already applied, the server returns the cached reply without re-executing the mutation, preventing duplicate charges or double increments.
3. **Why that matters (`information`):** Network timeouts provide zero information about whether the remote side-effect occurred. Server-side state must supply the missing history to achieve at-most-once semantics.
4. **Simple picture:** Writing a unique check number on every bank check so if you accidentally mail a photocopy of check #104 twice, the teller sees #104 was already cashed and refuses to pay it again.
5. **Disproof test:** If a server loses its deduplication table across a reboot while clients still retry old requests, a retried non-idempotent operation executes a second time.

## 2. Course Context & Boundaries
- **MIT 6.5840 Anchors:** `LEC 2 (fk): RPC and Threads` (`kv.go`, `vote examples`), `Lab 2: Key/Value server`, and `Lab 4: KV Raft` (linearizable duplicate detection across Raft leader changes).
- **Scope Boundary:** Covers at-most-once RPC semantics. Unbounded deduplication tables grow forever unless clients advance a single monotonic sequence number per client session so older entries can be garbage-collected once acknowledged.

## 3. Deterministic Verification Link
- **Lab:** `labs/lab02_idempotency_and_duplicate_rpc_detection.py` simulates dropped requests and dropped replies over a lossy network, comparing naive retries (which over-increment state) against `(client_id, seq_num)` deduplication (which preserves exact-once state updates).
