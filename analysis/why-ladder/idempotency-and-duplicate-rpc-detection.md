# Why Unique Request IDs Make Retries Safe Over Unreliable Networks

> **Review status:** `draft_awaiting_meaning_review` | **Claims allowed:** `false`

## Provenance

- **Packet ID:** `course_concept:mit65840-rpc-idempotency`
- **Kind:** `course_lecture`
- **Source:** `raw-material/sources/mit-65840-schedule.html`
- **SHA-256:** `907861ca7e9d06d8c84051805a28308e391bb069684f166b0d74e07e48ac9e31`
- **Inspection scope:** `selected_sections_read`

## 5-Rung Why-Ladder

1. **What changed:** Clients tag every mutating request with a unique client ID and sequence number, and servers cache applied results in a deduplication table before re-executing.
2. **Why it helps:** When a reply packet is lost, the client cannot tell whether the server crashed before or after executing the charge; tagging each request ensures retries return the saved result instead of charging twice.
3. **Why that matters (`information` limit):** Over an asynchronous network, dropped requests and dropped replies are indistinguishable, so naive retries duplicate non-idempotent side effects.
4. **Simple picture:** Writing a unique check number on every bank check so if you accidentally mail a photocopy of check #104 twice, the teller sees #104 was already cashed and refuses to pay it again.
5. **Disproof test:** If a server forgets its applied request table after a reboot while clients are still retrying old requests, duplicate charges can execute a second time.

## MML Layer 1 — Everyday Words First

- **Everyday words:** `stamp`, `retry`, `lost`, `twice`, `reply`
- **Question & purpose:** If your payment app times out after you click Pay, how can it safely retry without charging your card twice?
- **Plain answer:** When a reply never comes back, you cannot tell whether your request was lost on the way in or the reply was lost on the way out. Putting a unique number stamp on every request lets the server remember what it already ran. A retry with the same stamp simply hands back the saved reply instead of running twice.
- **Answer-changing condition:** If the server erases its memory of past stamps before the client stops retrying, a late retry can still run twice.

## MML Layer 2 — Analogy, Boundary & Transfer

- **Familiar situation:** Stamping a hand at a concert re-entry gate so the attendant knows you already paid when you walk back in.
- **What the analogy does NOT preserve:** A hand stamp only carries a yes/no ticket status, whereas an RPC deduplication table must also store the exact prior return value so the retrying client learns the outcome.
- **Unfamiliar transfer puzzle:** An automated warehouse robot sends 'move pallet +1 slot' over flaky Wi-Fi and retries on timeout. Sometimes pallets move two slots. How do you fix this at the protocol layer?
- **Same mechanism:** Relative increments are non-idempotent; attaching a unique operation ID + server-side applied-ID table enforces at-most-once execution.

### Transfer Rubric

- **Strong:** Adds unique client/sequence IDs and a durable server-side deduplication table (or converts to absolute target slot) to guarantee at-most-once semantics.
- **Partial:** Suggests lengthening the timeout without solving the lost-reply ambiguity.
- **Misconception:** Thinks TCP guarantees at-most-once application execution across server restarts.

## MML Layer 3 — Precise Terms & Evidence

| Formal term | Everyday anchor |
|---|---|
| **At-most-once RPC semantics** | Guaranteeing a retried request executes zero or one time, never twice, via unique request IDs. |
| **Idempotency key** | A client-generated unique token stored durably by the server to deduplicate retries. |

### Evidence Boundaries

- **Boundaries:** Covers at-most-once RPC deduplication from MIT 6.5840; unbounded tables require client sequence-number garbage collection.
- **Verification script:** `experiments/run_all.py`
- **Source spans:**
  - raw-material/sources/mit-65840-schedule.html: Lecture 2 RPC and Threads; Linearizable KV duplicate detection
