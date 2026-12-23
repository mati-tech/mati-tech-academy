---
title: Event-driven architecture
module: 2
position: 3
minutes: 35
objectives:
  - Use events, commands and messages
  - Choose between choreography and orchestration
  - Handle event schemas and ordering
skills: [architecture-styles-patterns]
sources:
  - title: "Martin Fowler: What do you mean by Event-Driven?"
    url: https://martinfowler.com/articles/201701-event-driven.html
  - title: "CloudEvents specification"
    url: https://cloudevents.io/
  - title: "Enterprise Integration Patterns"
    url: https://www.enterpriseintegrationpatterns.com/
---

## Why this matters

In an **event-driven architecture**, components announce that something happened ("OrderPaid") and other components react, without the publisher knowing who listens. This decouples teams and services, smooths load spikes, and makes it easy to add new reactions. It also brings new challenges: eventual consistency, duplicate and out-of-order messages, and flows that are harder to see.

## Messages: events, commands, queries

| Message | Meaning | Example | Receivers |
|---|---|---|---|
| **Event** | Something happened (past tense, a fact) | `OrderPaid` | Zero or more, unknown to the sender |
| **Command** | Do something (imperative) | `SendInvoice` | Exactly one intended handler |
| **Query** | Give me information | `GetOrderStatus` | One |

Fowler distinguishes kinds of event usage: **event notification** (thin events: "order 1043 paid", receivers call back for details), **event-carried state transfer** (events include the data receivers need, reducing calls), **event sourcing** (the event log is the source of truth) and **CQRS** (separate write and read models).

## Infrastructure

- **Message brokers/queues** (RabbitMQ, Amazon SQS, ActiveMQ): work distribution, commands, routing.
- **Event streams/logs** (Apache Kafka, Redpanda, Pulsar, Kinesis): durable ordered logs that many consumers read at their own pace and can replay.
- In a modular monolith, an **in-process event bus** gives the same decoupling without infrastructure.

## Choreography versus orchestration

- **Choreography**: each service reacts to events and emits its own; no central controller. Loose coupling, but the overall flow is implicit and can be hard to follow or change.
- **Orchestration**: a coordinator (a workflow engine like Temporal or Camunda, or an orchestrator service) tells participants what to do. The flow is explicit and easier to monitor, at the cost of a central component.

Use choreography for simple reactions ("when a student enrols, send a welcome email"), orchestration for multi-step business processes with compensation (lesson 4.1).

## Consumers must handle reality

Most brokers deliver **at least once**, so consumers see **duplicates**; ordering is guaranteed only within a partition or queue; and consumers may fall behind. Design **idempotent consumers**:

```python
from dataclasses import dataclass, field

@dataclass
class Event:
    id: str
    type: str
    data: dict
    version: int = 1

@dataclass
class Bus:                                          # in-process stand-in for a broker
    handlers: dict = field(default_factory=dict)
    def subscribe(self, type_, fn): self.handlers.setdefault(type_, []).append(fn)
    def publish(self, e: Event):
        for fn in self.handlers.get(e.type, []): fn(e)

class EnrolmentProjection:                          # read model: courses per student
    def __init__(self): self.seen, self.courses = set(), {}
    def on_enrolled(self, e: Event):
        if e.id in self.seen:                        # idempotency: ignore duplicate deliveries
            print(f"  projection: duplicate {e.id} ignored"); return
        self.seen.add(e.id)
        d = e.data if e.version >= 2 else {**e.data, "cohort": "unknown"}   # tolerate old schema versions
        self.courses.setdefault(d["student"], []).append((d["course"], d["cohort"]))

class WelcomeEmails:
    def __init__(self): self.sent = set()
    def on_enrolled(self, e: Event):
        key = (e.data["student"], e.data["course"])
        if key in self.sent: return
        self.sent.add(key); print(f"  email: welcome {e.data['student']} to {e.data['course']}")

bus, proj, mail = Bus(), EnrolmentProjection(), WelcomeEmails()
for h in (proj.on_enrolled, mail.on_enrolled): bus.subscribe("StudentEnrolled", h)

events = [Event("e1", "StudentEnrolled", {"student": "anna", "course": "python-101"}, version=1),
          Event("e2", "StudentEnrolled", {"student": "anna", "course": "sql-201", "cohort": "2027-01"}, version=2),
          Event("e2", "StudentEnrolled", {"student": "anna", "course": "sql-201", "cohort": "2027-01"}, version=2)]  # redelivery
for e in events:
    print(f"deliver {e.id}"); bus.publish(e)
print("read model:", proj.courses)
```

```text
deliver e1
  email: welcome anna to python-101
deliver e2
  email: welcome anna to sql-201
deliver e2
  projection: duplicate e2 ignored
read model: {'anna': [('python-101', 'unknown'), ('sql-201', '2027-01')]}
```

Other essentials:

- **Schemas and versioning**: define events explicitly (JSON Schema, Avro, Protobuf with a schema registry), make changes **backwards compatible** (add optional fields; don't rename or remove), and include a version. CloudEvents standardises envelope metadata (id, source, type, time).
- **Ordering**: partition by a key (student ID, order ID) when order matters per entity.
- **Dead-letter queues** for messages that keep failing, with alerts.
- **Observability**: correlation IDs carried through events, and tracing across asynchronous hops.

## Common mistakes

- **Using events as remote commands** ("UpdateCustomerTable"), coupling services anyway.
- **Assuming exactly-once delivery**, causing double emails or charges.
- **Breaking event schemas** without versioning.
- **Long choreographies** nobody can explain end to end.
- **Publishing events outside the database transaction**, losing or inventing events (fix: outbox, lesson 4.1).

## Try it

When a student pays for a course: grant access, send a receipt, notify the teacher and update analytics. Design the event flow.

Possible answer: the payments service publishes `PaymentSucceeded {payment_id, order_id, student_id, course_id, amount}` (via an outbox, with the order ID as partition key). Subscribers: enrolment grants access (idempotent by order ID), billing sends a receipt (idempotent by payment ID), notifications informs the teacher, and analytics records the sale. Each consumer has a dead-letter queue and retries. Choreography suits this because the reactions are independent; refunds might use an orchestrated process.

## Summary

- Events announce facts; commands request actions; event-driven designs decouple producers from consumers.
- Choose choreography for simple independent reactions and orchestration for explicit multi-step processes.
- Handle at-least-once delivery with idempotent consumers, version schemas compatibly, partition for ordering, and monitor with DLQs and tracing.

## Key terms

- **Event:** A record of something that happened.
- **Command:** A request for a specific action.
- **Message broker / event stream:** Infrastructure delivering messages or storing ordered event logs.
- **Choreography / orchestration:** Decentralised reactions / central coordination.
- **Idempotent consumer:** A consumer that handles duplicates safely.
- **Dead-letter queue:** A queue for messages that repeatedly fail processing.
