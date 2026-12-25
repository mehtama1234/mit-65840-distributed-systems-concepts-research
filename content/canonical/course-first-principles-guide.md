---
course: mit-65840-distributed-systems-concepts-research
fundamental_limit: information
review_status: draft_awaiting_meaning_review
claims_allowed: false
---

# Distributed Systems From First Principles

> Across real networks, messages always delay, duplicate, or vanish and servers always crash — so reliable systems never assume perfection and instead lock shared truth behind majority votes and safe retries.

## Networks Always Drop Packets — Majority Votes Keep Shared Truth Intact
<!-- section:core -->
*A server cannot tell whether a silent partner crashed or just hit a slow wire, so two isolated halves must never both accept conflicting updates.*

**The Question:** Why do multi-server databases and cloud services silently lose money or corrupt records during brief network hiccups, and how do majority-vote logs stop that?

When a program runs on one computer, memory stays consistent. The moment you spread data across several servers for speed or backup, real networks drop packets, deliver messages twice, and temporarily split one group of servers into two isolated halves. If both halves keep accepting writes independently, they record two conflicting histories that cannot be merged cleanly. Requiring a strict majority vote before committing any change — and tagging every request with a unique key so retries never charge twice — keeps shared state unbroken even through crashes.

## Five Whys: From Corrupted Cloud Records Down to Distributed Information Limits
<!-- section:whys -->
*Five steps from everyday server outages down to why consensus and safe retries rule.*

1. **Why do systems spread across multiple servers corrupt data when a single cable flickers?**
   A brief network split leaves two servers unable to talk; if both keep updating local copies, they create conflicting versions of the same account.
2. **Why can a server not simply wait until it is sure its partner crashed?**
   Over an unpredictable network, a dead server and a very slow cable look completely identical from the outside.
3. **Why does requiring a strict majority vote prevent two halves from writing conflicting truths?**
   Any two strict majorities of a fixed server group must overlap by at least one server, making it impossible for two isolated sides to both commit updates.
4. **Why do retried network requests still cause double charges without unique request keys?**
   If a reply gets lost after the server finished the payment, the client retries; without a stored receipt key, the server runs the payment a second time.
5. **What hard limit sits at the bottom?**
   Information cannot travel instantaneously across unreliable links: during a network split, a system must choose between pausing the minority side or risking conflicting state.

## Where Distributed Consensus Works — and Where It Stops
<!-- section:boundary -->
*The exact boundary between strict global consistency and local speed.*

- **What Works Today:** Majority-vote replicated logs, unique safe-to-repeat request keys, lease-based leadership, and clean sharded transactions.
- **Physical Reality:** If five servers split into three and two, only the group of three holds a majority and commits updates. The group of two pauses safely until the wire heals.
- **Where This Rule Stops:** Requiring a global majority across continents adds unavoidable speed-of-light round-trip delay to every write, so read-heavy apps often relax consistency for non-critical data.
- **What Would Prove This Wrong:** If two completely disconnected server groups kept accepting independent writes to the same bank balance and never produced an overdraft or conflict on reconnect, distributed limits would fail.

*Draft under human review.*
