---
title: Monoliths, microservices and modular design
module: 4
position: 3
minutes: 30
objectives:
  - Compare monoliths, modular monoliths and microservices honestly
  - Decide when splitting a service pays off
  - Draw service boundaries around business capabilities and data ownership
  - Migrate gradually with the strangler fig pattern
skills: [system-design-fundamentals, distributed-systems-reliability]
sources:
  - title: "Martin Fowler: Microservices"
    url: https://martinfowler.com/articles/microservices.html
  - title: "Martin Fowler: MonolithFirst"
    url: https://martinfowler.com/bliki/MonolithFirst.html
  - title: "Sam Newman: Building Microservices (O'Reilly)"
    url: https://samnewman.io/books/building_microservices_2nd_edition/
  - title: "Martin Fowler: Strangler Fig Application"
    url: https://martinfowler.com/bliki/StranglerFigApplication.html
---

## Why this matters

"Should we use microservices?" is one of the most expensive architecture decisions. Split too early and a small team spends its time on network calls, deployments and distributed debugging instead of features. Never split and a large organisation's teams block each other in one giant codebase. The answer depends on team size and the problem, not on fashion.

## The options

- **Monolith:** one deployable application with one database. Simple to develop, test, deploy and debug; calls are function calls; transactions are easy. Risks as it grows: tangled code, slow builds, one team's change breaking another's, scaling everything together.
- **Modular monolith:** still one deployable, but with strict internal modules (orders, payments, catalogue), each owning its tables, communicating through defined interfaces. Most of the organisational benefit of microservices without the distributed-systems cost. A great default.
- **Microservices:** independently deployable services, each owning its data, communicating over the network.

| Microservices give | Microservices cost |
| --- | --- |
| Teams deploy independently | Network calls: latency, failures, retries |
| Scale and choose technology per service | Distributed data: no cross-service transactions (sagas, outbox) |
| Fault isolation (if designed for it) | Much more operations: CI/CD, observability, service discovery, security between services |
| Smaller codebases per team | Harder testing and debugging across services |

A useful rule: the number of services should roughly follow the number of **teams** (Conway's law: systems mirror the communication structure of the organisation).

## When to split

Good reasons, backed by evidence:

- Separate **teams** constantly block each other in one codebase and deployment.
- A part has very different **scaling** or **reliability** needs (video transcoding, a payments core that must be extremely stable).
- A part needs a different **technology** (ML model serving in Python next to a Java core).
- **Security or compliance** isolation (card data in a small, audited service).

Bad reasons: "it's modern", "Netflix does it", a team of three.

## Drawing boundaries

- Split by **business capability** (catalogue, ordering, payments, shipping, accounts), not technical layers ("database service", "validation service").
- Each service **owns its data**; others access it only through its API or events. **No shared database** between services (that couples them as tightly as a monolith, without the benefits).
- Aim for **high cohesion, low coupling**: a typical feature change should touch one service.
- **Domain-driven design** helps: bounded contexts, where a term like "customer" has one consistent meaning.
- Watch for **chatty boundaries**: if service A calls B ten times per request, the boundary is probably wrong.

## Migrating: strangler fig

Don't rewrite everything at once. Put a proxy or gateway in front of the monolith, build new functionality (or extract one capability) as a service, route that path to it, and repeat. The monolith shrinks over time while the system keeps running.

```text
clients ─► gateway ─┬─ /payments/*  ─► payments service (new, own DB)
                    └─ everything else ─► monolith
```

Extract first the parts with the clearest boundaries and the strongest reason to split.

## Common mistakes

- **Microservices for a small team or a new product** whose boundaries aren't known yet.
- **A distributed monolith**: services that must deploy together and share a database.
- **Splitting by technical layer.**
- **Big-bang rewrites.**

## Try it

1. A startup with 4 developers is building a tutoring marketplace. Monolith or microservices? What would you do to keep options open?
2. A company's single codebase is worked on by 12 teams and deployments are queued for days; payment changes need extra compliance review. What would you extract first and how?

Possible answers: 1. A modular monolith with clear modules (users, tutors, bookings, payments) owning their own tables, good tests and CI; split later only if team or scaling needs appear. 2. Extract payments first (clear boundary, compliance isolation): define its API, give it its own database, route payment endpoints through the gateway to the new service (strangler fig), publish events for others, and move other capabilities later as teams need independence.

## Summary

- Monoliths are simple; modular monoliths add clear boundaries; microservices add independence at a high operational cost.
- Split for team independence, distinct scaling or reliability, technology or compliance reasons, not fashion.
- Draw boundaries by business capability with data ownership and no shared databases.
- Migrate gradually with the strangler fig pattern.

## Key terms

- **Monolith:** One deployable application.
- **Modular monolith:** One deployable with strongly separated internal modules.
- **Microservice:** An independently deployable service owning its data.
- **Conway's law:** System structure mirrors organisational communication.
- **Bounded context:** A boundary within which a domain model is consistent.
- **Strangler fig pattern:** Gradually replacing parts of a system behind a routing layer.
