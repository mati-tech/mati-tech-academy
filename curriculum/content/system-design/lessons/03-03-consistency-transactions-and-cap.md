---
title: Consistency, transactions and CAP
module: 3
position: 3
minutes: 35
objectives:
  - Explain strong, eventual and causal consistency
  - Apply the CAP theorem and PACELC to real design choices
  - Use transactions and isolation levels correctly
  - Keep data consistent across services with the outbox pattern and sagas
skills: [scalable-data-design, distributed-systems-reliability]
sources:
  - title: "Martin Kleppmann: Designing Data-Intensive Applications, chapters 7 and 9"
    url: https://dataintensive.net/
  - title: "PostgreSQL documentation: Transaction isolation"
    url: https://www.postgresql.org/docs/current/transaction-iso.html
  - title: "microservices.io: Saga pattern"
    url: https://microservices.io/patterns/data/saga.html
  - title: "microservices.io: Transactional outbox"
    url: https://microservices.io/patterns/data/transactional-outbox.html
---

## Why this matters

When data is copied across machines and services, "what's the current value?" stops having a simple answer. Two customers booking the last seat, a payment recorded but the order not created, a like count that differs between devices: these are consistency problems. Knowing which guarantees you need, and how to get them, prevents real money and trust from being lost.

## Consistency models

- **Strong (linearizable):** every read sees the latest write, as if there were one copy. Needed for balances, inventory at checkout, unique usernames, leader election.
- **Eventual:** replicas converge if writes stop; reads may be stale for a while. Fine for like counts, feeds, view counters, search indexes.
- **Causal / read-your-writes / monotonic reads:** in between; users see their own changes and never go "back in time". Often what users actually notice.

## CAP and PACELC

**CAP:** when a **network partition** separates nodes, a distributed system must choose between **consistency** (refuse some requests to avoid conflicting data) and **availability** (answer everything, possibly with stale or conflicting data). Partitions happen, so the real choice is C or A **during** a partition.

**PACELC** adds: **E**lse (no partition), the choice is between **L**atency and **C**onsistency, because coordinating replicas takes time, especially across regions.

| System style | During partition | Normally |
| --- | --- | --- |
| Single-leader SQL with sync standby, Spanner, etcd | Consistency (minority side rejects writes) | Consistency (some latency) |
| Cassandra, DynamoDB (default) | Availability | Latency (eventual consistency, tunable) |

Many databases let you choose per operation (Cassandra quorum reads/writes, DynamoDB strongly consistent reads).

**Design by data type**, not one rule for everything: strong consistency for money and stock, eventual for counters and feeds.

## Transactions

ACID transactions in one database make multi-step changes all-or-nothing:

```sql
BEGIN;
UPDATE accounts SET balance = balance - 500 WHERE id = 1 AND balance >= 500;   -- check rows affected = 1
UPDATE accounts SET balance = balance + 500 WHERE id = 2;
INSERT INTO transfers (from_id, to_id, amount) VALUES (1, 2, 500);
COMMIT;
```

**Isolation levels** decide what concurrent transactions see. PostgreSQL defaults to **Read Committed**, which allows anomalies such as lost updates in read-modify-write code. Protect critical logic with:

- Atomic updates (`SET stock = stock - 1 WHERE id = 7 AND stock > 0`).
- Row locks (`SELECT ... FOR UPDATE`).
- **Serializable** isolation (retry on serialization errors).
- Unique constraints (the database guarantees "only one").
- Optimistic concurrency (a `version` column checked on update).

## Across services: no distributed transaction

When the order service and the payment service have separate databases, there's no shared transaction (two-phase commit exists but is fragile and rarely used across services). Two patterns:

**Transactional outbox:** to change your database **and** publish an event reliably, write the event into an `outbox` table in the **same transaction**; a relay (or CDC with Debezium) publishes it to the queue afterwards. No "saved but event lost" or "event sent but save rolled back".

```sql
BEGIN;
INSERT INTO orders (id, user_id, total, status) VALUES ('o-77', 42, 1200, 'pending');
INSERT INTO outbox (id, topic, payload) VALUES (gen_random_uuid(), 'order.created', '{"order_id":"o-77","total":1200}');
COMMIT;
```

**Saga:** a business process across services as a series of local transactions, each with a **compensating action** if a later step fails:

```text
1. Order service: create order (pending)          ↶ compensate: cancel order
2. Payment service: charge card                   ↶ compensate: refund
3. Inventory service: reserve items               ↶ compensate: release items
4. Order service: mark confirmed
If step 3 fails → refund (2) → cancel order (1)
```

Sagas are coordinated by a central **orchestrator** (a workflow engine such as Temporal, or an order-service state machine) or by **choreography** (services react to each other's events). Consumers must be **idempotent** (module 5), because events can arrive twice.

## Common mistakes

- **Read-modify-write without locks or atomic updates** ("two buyers got the last seat").
- **Eventual consistency for money.**
- **Updating the database and publishing an event separately**, so one can fail without the other.
- **Strong global consistency for everything**, paying latency and availability where it isn't needed.

## Try it

1. A cinema booking site sometimes sells the same seat twice. Give two database-level fixes.
2. After payment succeeds, creating the shipment fails. How should a saga handle it?

Possible answers: 1. A unique constraint on (showing_id, seat_id) in the bookings table so the second insert fails, or `SELECT ... FOR UPDATE` on the seat row (or an atomic conditional update) inside a transaction; with serializable isolation as an alternative. 2. Retry the shipment step (with idempotency) for transient errors; if it fails permanently, run compensations: refund the payment and cancel or flag the order, and notify the customer.

## Summary

- Strong consistency for money, stock and uniqueness; eventual for counters and feeds; read-your-writes where users notice.
- CAP: during a partition, choose consistency or availability; PACELC: otherwise, latency or consistency.
- Use transactions with atomic updates, locks, constraints or serializable isolation for critical logic.
- Across services: transactional outbox for reliable events, sagas with compensations for multi-step processes.

## Key terms

- **Linearizability:** The strongest consistency: reads always see the latest write.
- **Eventual consistency:** Replicas converge over time.
- **Network partition:** A failure splitting nodes into groups that can't communicate.
- **Isolation level:** The degree to which concurrent transactions see each other's effects.
- **Transactional outbox:** Writing events in the same transaction as data, then publishing them.
- **Saga:** A sequence of local transactions with compensating actions.
