---
title: Data ownership and consistency
module: 4
position: 1
minutes: 35
objectives:
  - Apply database-per-service ownership
  - Use the outbox pattern
  - Coordinate with sagas
skills: [architecture-styles-patterns]
sources:
  - title: "microservices.io: Transactional outbox"
    url: https://microservices.io/patterns/data/transactional-outbox.html
  - title: "microservices.io: Saga"
    url: https://microservices.io/patterns/data/saga.html
  - title: "Martin Fowler: CQRS"
    url: https://martinfowler.com/bliki/CQRS.html
---

## Why this matters

Data outlives code, and shared data is the strongest coupling there is. When several services read and write the same tables, none can change its schema or scale independently. But once each component owns its data, a single business transaction spanning several of them can no longer use one database transaction. Architects need patterns for both sides of this trade-off.

## Data ownership

- Each service (or module) **owns its data**; others access it only through its API or events.
- No shared tables, no cross-service joins. Read models that need data from several owners are built from **events** (or periodic replication) into a separate store.
- **CQRS** (command query responsibility segregation): separate the model that handles writes (with invariants) from read models optimised for queries (denormalised, possibly in another database or a search index), updated from events.

## The dual-write problem and the outbox

A service updates its database **and** publishes an event. If it does both separately, a crash between them loses the event (or publishes an event for a change that was rolled back). The **transactional outbox** writes the event into an `outbox` table **in the same transaction** as the business change; a relay process publishes outbox rows to the broker and marks them sent.

```python
import sqlite3, json

db = sqlite3.connect(":memory:")
db.executescript("""
CREATE TABLE orders(id INTEGER PRIMARY KEY, student TEXT, course TEXT, status TEXT);
CREATE TABLE outbox(id INTEGER PRIMARY KEY, type TEXT, payload TEXT, sent INTEGER DEFAULT 0);
""")

def place_order(student, course, crash_before_commit=False):
    with db:                                              # one transaction for state + event
        cur = db.execute("INSERT INTO orders(student, course, status) VALUES (?, ?, 'pending')", (student, course))
        db.execute("INSERT INTO outbox(type, payload) VALUES (?, ?)",
                   ("OrderPlaced", json.dumps({"order_id": cur.lastrowid, "student": student, "course": course})))
        if crash_before_commit: raise RuntimeError("process crashed")

def relay(publish):                                       # runs separately; at-least-once delivery
    rows = db.execute("SELECT id, type, payload FROM outbox WHERE sent = 0 ORDER BY id").fetchall()
    for oid, type_, payload in rows:
        publish(type_, json.loads(payload))
        with db: db.execute("UPDATE outbox SET sent = 1 WHERE id = ?", (oid,))

place_order("anna", "python-101")
try: place_order("ivan", "sql-201", crash_before_commit=True)
except RuntimeError as e: print("crash:", e)
print("orders:", db.execute("SELECT id, student, status FROM orders").fetchall())
relay(lambda t, p: print("published", t, p))
print("unsent after relay:", db.execute("SELECT COUNT(*) FROM outbox WHERE sent = 0").fetchone()[0])
```

```text
crash: process crashed
orders: [(1, 'anna', 'pending')]
published OrderPlaced {'order_id': 1, 'student': 'anna', 'course': 'python-101'}
unsent after relay: 0
```

The crashed order left neither a row nor an event: state and event are always consistent. The relay can publish a message twice (if it crashes after publishing but before marking it sent), so consumers stay idempotent (lesson 2.3). Change data capture tools (Debezium) can read the outbox from the database log instead of polling.

## Sagas

A **saga** is a sequence of local transactions, each in one service, with **compensating actions** to undo earlier steps if a later one fails:

| Step | Service | Action | Compensation |
|---|---|---|---|
| 1 | Orders | Create order (pending) | Cancel order |
| 2 | Billing | Charge card | Refund |
| 3 | Enrolment | Reserve a seat | Release seat |
| 4 | Orders | Mark order confirmed | — |

If step 3 fails (course full), the saga refunds the payment and cancels the order. Sagas can be **choreographed** (each service reacts to events) or **orchestrated** (a coordinator or workflow engine drives the steps, which is easier to follow for long flows). Design implications:

- Intermediate states are **visible** (an order is "pending" for a while), so the UI and other services must handle them.
- Compensations are **business actions** (a refund isn't an undo; it may have fees), designed with domain experts.
- Steps and compensations must be **idempotent** and retryable.

## Choosing consistency

Not everything needs to be eventually consistent. Keep invariants that must hold **at all times** (no overselling of seats) inside **one** owner's transaction boundary (an aggregate, as in the Object-Oriented Design course); accept eventual consistency **between** owners where the business tolerates short delays (analytics, notifications, search).

## Common mistakes

- **Shared databases** between services.
- **Dual writes** (database then broker) without an outbox.
- **Distributed two-phase commit** across services, which blocks and couples availability.
- **Sagas without compensations** for every step that can fail later.
- **Splitting data whose invariants must be strongly consistent** across services.

## Try it

A hotel booking platform has Booking, Payment and Loyalty services. Booking a room charges the card and awards points. Design the consistency approach.

Possible answer: an orchestrated saga: Booking creates a reservation in "held" state (with expiry) and writes `BookingRequested` via outbox; Payment charges (idempotent by booking ID) and emits `PaymentSucceeded` or `PaymentFailed`; on success Booking confirms the reservation; Loyalty awards points asynchronously on `BookingConfirmed` (eventually consistent, idempotent by booking ID). On failure, Booking releases the hold; if confirmation fails after payment, a refund compensation runs. Room availability stays strongly consistent inside Booking.

## Summary

- Each service owns its data; others use its API, events and separately built read models (CQRS).
- The transactional outbox keeps state changes and published events consistent; consumers remain idempotent.
- Sagas coordinate multi-service transactions with local steps and compensations; keep must-always-hold invariants within one owner.

## Key terms

- **Database per service:** Each service owns and alone accesses its data store.
- **Dual-write problem:** Inconsistency from writing to two systems without a shared transaction.
- **Transactional outbox:** Storing outgoing events in the same transaction as state changes.
- **Saga:** A sequence of local transactions with compensating actions.
- **Compensating action:** A business action that semantically undoes an earlier step.
- **CQRS:** Separating write and read models.
