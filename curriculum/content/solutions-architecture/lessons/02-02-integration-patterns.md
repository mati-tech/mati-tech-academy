---
title: Integration patterns
module: 2
position: 2
minutes: 40
objectives:
  - Choose between APIs, messaging, files and ETL
  - Design for idempotency and failure
  - Use integration platforms appropriately
skills: [solution-requirements-design, solution-quality-tradeoffs]
sources:
  - title: "Hohpe and Woolf: Enterprise Integration Patterns"
    url: https://www.enterpriseintegrationpatterns.com/
  - title: "Chris Richardson: Transactional outbox pattern"
    url: https://microservices.io/patterns/data/transactional-outbox.html
  - title: "Stripe: Designing robust and predictable APIs with idempotency"
    url: https://stripe.com/blog/idempotency
---

## Why this matters

Almost every solution has to talk to other systems: the ERP, the CRM, a payment provider, a warehouse system, a government portal, partners' systems. Integration is where projects most often slip: undocumented interfaces, systems that are down at night, duplicate orders after retries, data that doesn't match. Choosing the right pattern and designing for failure from the start avoids most of it.

## The main patterns

| Pattern | How | Good for | Watch out for |
|---|---|---|---|
| **Synchronous API** (REST, gRPC, GraphQL) | Caller waits for a response | Queries, user-facing actions needing an immediate answer | Caller's availability depends on callee; latency adds up |
| **Asynchronous messaging** (queues, Kafka, RabbitMQ) | Producer sends a message; consumers process later | Decoupling, smoothing load, workflows, events for many consumers | Duplicates, ordering, eventual consistency, monitoring queues |
| **Events / publish–subscribe** | "OrderPlaced" published; any interested system reacts | Adding consumers without changing the producer | Event schema evolution; knowing who depends on what |
| **Batch file transfer** (SFTP, object storage) | Files exchanged on a schedule | Large volumes, legacy and partner systems, banks | Latency (hours), partial files, format drift |
| **ETL/ELT and change data capture** | Data copied from source to target stores | Analytics, data warehouses, migrations | Copies drifting; source schema changes |
| **Shared database** | Systems read each other's tables | Almost never a good idea between systems | Tight coupling, no ownership |

**Integration platforms** (iPaaS such as MuleSoft or Boomi, open-source like Apache Camel, n8n or Node-RED for simpler flows, or domestic ESB products) help when there are many systems and transformations; for a few integrations, plain APIs and a message broker may be simpler.

## Designing for failure

Networks fail, systems restart, messages are delivered twice. Key techniques:

- **Timeouts and retries with backoff** (and limits), plus **circuit breakers** to stop hammering a failing system.
- **Idempotency**: processing the same request or message twice has the same effect as once, using idempotency keys or natural keys.
- **Transactional outbox**: write the business change and the outgoing message in the same database transaction, then publish from the outbox; avoids "saved but not sent" or "sent but not saved".
- **Dead-letter queues** for messages that keep failing, with alerting and replay.
- **Reconciliation** jobs that compare totals between systems daily.

A consumer that survives duplicates and a flaky downstream system:

```python
import random

random.seed(3)
processed_keys, erp_orders, dead_letters = set(), [], []

def erp_create_order(order):                      # flaky downstream system
    if random.random() < 0.3:
        raise TimeoutError("ERP timeout")
    erp_orders.append(order["id"])

def handle(message, max_attempts=4):
    key = message["idempotency_key"]
    if key in processed_keys:
        return "duplicate ignored"
    for attempt in range(1, max_attempts + 1):
        try:
            erp_create_order(message)
            processed_keys.add(key)              # in practice: stored in the same transaction as the effect
            return f"ok after {attempt} attempt(s)"
        except TimeoutError:
            pass                                 # real code: sleep with exponential backoff + jitter
    dead_letters.append(message["id"])
    return "moved to dead-letter queue"

stream = [{"id": f"ORD-{i}", "idempotency_key": f"k{i}"} for i in range(1, 9)]
stream.insert(4, dict(stream[2]))                # the broker redelivers ORD-3 (at-least-once delivery)
stream.insert(7, dict(stream[5]))                # and ORD-5
for m in stream:
    print(f"{m['id']:6} {handle(m)}")
print(f"\nmessages received {len(stream)}, orders created in ERP {len(erp_orders)} (unique {len(set(erp_orders))}), dead letters {dead_letters}")
```

```text
ORD-1  ok after 2 attempt(s)
ORD-2  ok after 1 attempt(s)
ORD-3  ok after 1 attempt(s)
ORD-4  ok after 1 attempt(s)
ORD-3  duplicate ignored
ORD-5  ok after 3 attempt(s)
ORD-6  ok after 3 attempt(s)
ORD-5  duplicate ignored
ORD-7  ok after 1 attempt(s)
ORD-8  ok after 1 attempt(s)

messages received 10, orders created in ERP 8 (unique 8), dead letters []
```

Redelivered messages were ignored, timeouts were retried, and each order was created exactly once. One subtle gap remains on purpose: if the ERP had actually created the order before timing out, the retry would create a duplicate; that's why the downstream API itself should accept an idempotency key (as payment APIs like Stripe's do).

## Contracts and ownership

Treat interfaces as products: documented contracts (OpenAPI, AsyncAPI, schema registries for events), versioning rules (additive changes; deprecation periods), named owners, test environments, and monitoring of integration health (error rates, queue depth, reconciliation differences).

## Common mistakes

- **Synchronous calls everywhere**, so one slow system blocks all.
- **No idempotency**, creating duplicate orders and payments on retry.
- **Shared databases between systems.**
- **Point-to-point spaghetti** of dozens of custom integrations with no inventory.
- **No reconciliation**, so mismatches are found by accountants months later.

## Try it

A web shop must send each confirmed order to the warehouse system (which is down for maintenance every night from 01:00 to 03:00) and to the ERP for invoicing. Design the integration.

Possible answer: on confirmation, the shop writes the order and an "OrderConfirmed" event to an outbox in the same transaction; a publisher sends events to a message broker; separate consumers for the warehouse and the ERP pull from their own queues, call the target APIs with the order ID as idempotency key, retry with backoff, and simply wait during the nightly maintenance (messages queue up and drain after 03:00); failing messages go to dead-letter queues with alerts; a daily reconciliation compares order counts and totals across shop, warehouse and ERP; contracts documented in AsyncAPI.

## Summary

- Choose synchronous APIs for immediate answers, messaging and events for decoupling and load smoothing, files for bulk and legacy, ETL/CDC for analytics; avoid shared databases.
- Design for failure: timeouts, retries with backoff, circuit breakers, idempotency keys, transactional outbox, dead-letter queues and reconciliation.
- Manage interfaces as products with contracts, versioning, owners and monitoring.

## Key terms

- **Idempotency:** Repeating an operation has the same effect as doing it once.
- **At-least-once delivery:** Messages may arrive more than once.
- **Transactional outbox:** Storing outgoing messages in the same transaction as data changes.
- **Dead-letter queue:** Where unprocessable messages go.
- **Circuit breaker:** Stops calls to a failing dependency for a while.
- **Change data capture (CDC):** Streaming database changes to other systems.
