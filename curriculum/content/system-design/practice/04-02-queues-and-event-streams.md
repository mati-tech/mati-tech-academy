---
title: Reliable asynchronous processing
kind: homework
submit: [link, text]
points: 25
minutes: 180
---

## Task

Build a small order system with Docker Compose: an order API with PostgreSQL, a message broker (RabbitMQ, Redis Streams or Kafka/Redpanda) and two consumers (email and inventory).

1. Creating an order writes the order **and** an outbox row in one transaction; a relay publishes outbox events to the broker.
2. Consumers acknowledge only after processing and are **idempotent** (deduplication by event ID in the same transaction as their change).
3. Failing messages are retried with backoff and moved to a dead-letter queue after N attempts.
4. Demonstrate: (a) kill a consumer mid-processing and show no message is lost; (b) publish the same event twice and show it's applied once; (c) a poison message ends in the DLQ; (d) stopping the broker doesn't lose orders (the outbox catches up).
5. Add an idempotency key to `POST /orders` and show a retried request doesn't create a second order.

## What to hand in

A link to the repository and a text answer with evidence (logs, queries, screenshots) for each demonstration and a diagram of the flow.

## How it's graded

| Criterion | Points |
| --- | --- |
| Transactional outbox working | 6 |
| Idempotent consumers with correct acknowledgement | 6 |
| Retries, backoff and dead-letter queue | 5 |
| Failure demonstrations | 5 |
| Idempotent order creation | 3 |
