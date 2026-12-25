# Server-Side Sequence Tables Turn Uncertain Network Retries Into Exact-Once Updates

- **review_status:** `draft_awaiting_meaning_review`
- **claims_allowed:** `false`
- **Primary Source:** `raw-material/sources/mit-65840-schedule.html` (SHA-256: `907861ca7e9d06d8c84051805a28308e391bb069684f166b0d74e07e48ac9e31`, `inspection_scope: selected_sections_read` — `LEC 2 (fk): RPC and Threads`, `Lab 2: Key/Value server`, `Lab 4: key-value Raft`)
- **Concept Note:** `analysis/why-ladder/idempotency-and-duplicate-rpc-detection.json` (`id: course_concept:mit65840-rpc-idempotency`, `fundamental_limit: information`)
- **Verification Lab:** `labs/lab02_idempotency_and_duplicate_rpc_detection.py`

**Why does a client waiting on a silent network need the server to remember past requests before any retry can be safe?**

## 1. How the Mechanism Works (Plain-Language Breakdown)
Over an unreliable network, a client whose request times out cannot tell whether the request was lost on the way to the server or whether the server already ran the update and the reply was lost on the way back.

1. **What changed:** Clients attach a unique `(client_id, seq_num)` pair to every state-changing request, and the server records applied sequence numbers alongside their return values in a duplicate-detection table before replying.
2. **Why it helps:** When a client retries after a timeout, the server checks the table first. If `seq_num` was already applied, the server returns the saved reply without running the update a second time, preventing double charges or double increments.
3. **Why that matters (`information`):** A network timeout carries zero information about whether the remote change already happened. Server-side memory must supply the missing history to achieve at-most-once execution.
4. **Concrete example:** Numbering every paper check lets a bank teller see that check #104 was already cashed, so mailing a copy of check #104 after a lost receipt never pays out twice.
5. **Disproof test:** If a server loses its duplicate-detection table across a reboot while clients keep retrying old requests, a retried update runs a second time and corrupts the state.

## 2. Course Context & Boundaries
- **MIT 6.5840 Anchors:** `LEC 2 (fk): RPC and Threads` (`vote examples` and the key-value example), `Lab 2: Key/Value server`, and `Lab 4: key-value Raft` (linearizable duplicate detection across Raft leader changes).
- **Scope Boundary:** Covers at-most-once RPC execution. Duplicate tables grow without bound unless clients advance a single increasing sequence number per session so older entries can be discarded once acknowledged.

## 3. Deterministic Verification
- **Lab:** `labs/lab02_idempotency_and_duplicate_rpc_detection.py` simulates `200` expected operations across a lossy network with `124` total retries.
- **Verified Results:** Naive retries over-increment the state to `259`, whereas `(client_id, seq_num)` deduplication records `59` cache hits and preserves the exact balance of `200`.
