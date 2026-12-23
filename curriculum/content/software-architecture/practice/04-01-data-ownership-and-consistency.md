---
title: Outbox, saga and resilience prototype
kind: homework
submit: [link, text]
points: 20
minutes: 300
---

## Task

Build a small prototype (any language) with three components: Orders, Payments and Inventory, each with its own database (SQLite files are fine) and a message broker (RabbitMQ in Docker, Redis streams, or an in-process queue if necessary).

1. Implement the transactional outbox and a relay in Orders.
2. Implement an orchestrated or choreographed saga: create order → reserve stock → charge payment → confirm; with compensations when payment fails or stock runs out.
3. Make every consumer idempotent and prove it by redelivering messages.
4. Add a timeout and circuit breaker around a simulated slow payment provider with a sensible fallback.
5. Write tests or a script demonstrating success, payment failure, stock failure and duplicate messages.

## What to hand in

A link to the code and a text answer with a sequence diagram and test output.

## How it's graded

| Criterion | Points |
| --- | --- |
| Correct outbox and relay | 5 |
| Saga with compensations | 6 |
| Idempotent consumers | 4 |
| Resilience patterns | 3 |
| Demonstration and diagram | 2 |
