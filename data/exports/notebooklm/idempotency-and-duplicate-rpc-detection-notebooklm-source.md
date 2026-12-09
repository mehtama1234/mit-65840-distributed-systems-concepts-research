# mit-65840-distributed-systems-concepts-research — Why Unique Request IDs Make Retries Safe Over Unreliable Networks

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

---

# Why Unique Request IDs Make Retries Safe Over Unreliable Networks

> **Status:** `draft_awaiting_meaning_review` · `claims_allowed: false` · **Everyday words:** stamp, retry, lost, twice, reply

## Layer 1 — Everyday Puzzle & Plain Answer
**Puzzle:** If your payment app times out after you click Pay, how can it safely retry without charging your card twice?

When a reply never comes back, you cannot tell whether your request was lost on the way in or the reply was lost on the way out. Putting a unique number stamp on every request lets the server remember what it already ran. A retry with the same stamp simply hands back the saved reply instead of running twice. If the server erases its memory of past stamps before the client stops retrying, a late retry can still run twice.

## 5-Rung Why-Ladder (Fundamental Limit: `information`)
1. **What changed:** Clients tag every mutating request with a unique client ID and sequence number, and servers cache applied results in a deduplication table before re-executing.
2. **Why it helps:** When a reply packet is lost, the client cannot tell whether the server crashed before or after executing the charge; tagging each request ensures retries return the saved result instead of charging twice.
3. **Why that matters:** Over an asynchronous network, dropped requests and dropped replies are indistinguishable, so naive retries duplicate non-idempotent side effects.
4. **Simple picture:** Writing a unique check number on every bank check so if you accidentally mail a photocopy of check #104 twice, the teller sees #104 was already cashed and refuses to pay it again.
5. **What would disprove it:** If a server forgets its applied request table after a reboot while clients are still retrying old requests, duplicate charges can execute a second time.

## Layer 2 — Familiar Example, Break Point & Transfer Check
- **Familiar situation:** Stamping a hand at a concert re-entry gate so the attendant knows you already paid when you walk back in.
- **Where the analogy breaks:** A hand stamp only carries a yes/no ticket status, whereas a server deduplication table must also store the exact prior return value so the retrying client learns the outcome.
- **Boundary / counterexample:** Unbounded deduplication tables grow forever unless clients advance one sequence number at a time so older entries can be garbage-collected.
- **Transfer puzzle:** An automated warehouse robot sends 'move pallet +1 slot' over flaky Wi-Fi and retries on timeout, causing pallets to sometimes move two slots. *How do you fix this at the protocol layer so retries never double-move a pallet?*
  - *Strong answer:* Adds unique client/sequence IDs and a durable server-side deduplication table (or converts to absolute target slot) to guarantee at-most-once execution.
  - *Common misconception:* Thinks TCP guarantees at-most-once application execution across server restarts.

## Layer 3 — Technical Names & Provenance
- **Technical names:** **At-most-once RPC semantics** (guaranteeing a retried request runs zero or one time, never twice), **Idempotency key** (the unique stamp stored by the server to catch duplicate retries)
- **Source:** `raw-material/sources/mit-65840-schedule.html` (SHA-256: `907861ca7e9d06d8…`)
- **What proof does not establish:** Does not eliminate the need to persist or replicate the deduplication table across server crashes.
