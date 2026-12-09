# Why Unique Request IDs Make Retries Safe Over Unreliable Networks — Clean Companion Writeup

> **Domain:** `mit-65840-distributed-systems-concepts-research` · **Fundamental Limit:** `information` · **Status:** `draft_awaiting_meaning_review`

## 1. Plain-Language Takeaway
**Puzzle:** If your payment app times out after you click Pay, how can it safely retry without charging your card twice?

When a reply never comes back, you cannot tell whether your request was lost on the way in or the reply was lost on the way out. Putting a unique number stamp on every request lets the server remember what it already ran. A retry with the same stamp simply hands back the saved reply instead of running twice. If the server erases its memory of past stamps before the client stops retrying, a late retry can still run twice.

## 2. 5-Rung Why-Ladder
1. **What changed:** Clients tag every mutating request with a unique client ID and sequence number, and servers cache applied results in a deduplication table before re-executing.
2. **Why it helps:** When a reply packet is lost, the client cannot tell whether the server crashed before or after executing the charge; tagging each request ensures retries return the saved result instead of charging twice.
3. **Why that matters:** Over an asynchronous network, dropped requests and dropped replies are indistinguishable, so naive retries duplicate non-idempotent side effects.
4. **Simple picture:** Writing a unique check number on every bank check so if you accidentally mail a photocopy of check #104 twice, the teller sees #104 was already cashed and refuses to pay it again.
5. **What would disprove it:** If a server forgets its applied request table after a reboot while clients are still retrying old requests, duplicate charges can execute a second time.

## 3. Analogy & Where It Breaks
- **Familiar example:** Stamping a hand at a concert re-entry gate so the attendant knows you already paid when you walk back in.
- **Where it breaks:** A hand stamp only carries a yes/no ticket status, whereas a server deduplication table must also store the exact prior return value so the retrying client learns the outcome.

## 4. Active-Recall Transfer Check
- **Scenario:** An automated warehouse robot sends 'move pallet +1 slot' over flaky Wi-Fi and retries on timeout, causing pallets to sometimes move two slots.
- **Question:** *How do you fix this at the protocol layer so retries never double-move a pallet?*
- **Strong answer:** Adds unique client/sequence IDs and a durable server-side deduplication table (or converts to absolute target slot) to guarantee at-most-once execution.
- **Common misconception:** Thinks TCP guarantees at-most-once application execution across server restarts.
