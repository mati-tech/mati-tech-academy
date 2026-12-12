---
title: "Capstone: design, build and defend a scalable system"
kind: capstone
submit: [link, text]
points: 100
minutes: 1200
---

## The brief

Choose a real problem (for example a mobile-money transfer service, a national exam-results portal, a clinic appointment network, a marketplace for local sellers) and produce a complete system design, then build a working, scaled-down prototype of its most important path and prove that the design's key properties hold under load and failure.

## Part 1: design document

- Requirements (functional, non-functional with numbers, out of scope) and estimates for the full-scale system.
- API and data model; database choices justified by access patterns; replication, partitioning and consistency per data type.
- High-level architecture diagram and the main flows (sequence diagrams for the two most important).
- Caching and CDN strategy; asynchronous processing with queues/streams.
- Reliability: timeouts, retries, idempotency, circuit breakers, degradation, redundancy, DR with RPO/RTO.
- Protection: rate limits, load shedding, authentication and authorisation, encryption, secrets, privacy and abuse.
- Operations: SLOs, key metrics and alerts, deployment and rollback strategy, rough monthly cost.
- Trade-offs and alternatives you rejected, with reasons.

## Part 2: prototype

Build the core path (for example "send money" or "publish results and look them up") with Docker Compose or Kubernetes:

- At least two services, a relational database, a cache and a queue or stream.
- Idempotent write API, transactional outbox, idempotent consumers.
- Cache with invalidation; rate limiting; timeouts, retries and a circuit breaker on one dependency.
- Metrics dashboard showing RED and the cache hit rate.

## Part 3: evidence

- A load test reaching a defined target (scaled to your hardware) with latency percentiles.
- Failure experiments: kill a service, make a dependency slow, restart the broker; show what users experience and that no data is lost or duplicated.

## What to hand in

1. The design document (link).
2. The repository with the prototype, README and how to reproduce the tests.
3. A 15-minute recorded presentation defending the design, including what the experiments taught you.

## How it's graded

| Criterion | Points |
| --- | --- |
| Requirements, estimates and data design | 20 |
| Architecture, caching and async processing | 15 |
| Reliability and protection design | 15 |
| Prototype implementing the core patterns correctly | 20 |
| Load and failure evidence | 15 |
| Trade-off reasoning and presentation | 15 |

## Tips

- Keep the prototype small; the design document covers full scale.
- Decide your experiments early so you build what you need to measure.
- Use fictional data only.
