---
title: Modular monoliths and microservices
module: 2
position: 2
minutes: 35
objectives:
  - Compare monoliths, modular monoliths and microservices
  - Identify when microservices pay off
  - Avoid the distributed monolith
skills: [architecture-styles-patterns]
sources:
  - title: "Martin Fowler: Microservices"
    url: https://martinfowler.com/articles/microservices.html
  - title: "Martin Fowler: MonolithFirst"
    url: https://martinfowler.com/bliki/MonolithFirst.html
  - title: "microservices.io patterns"
    url: https://microservices.io/patterns/
---

## Why this matters

"Should we use microservices?" is one of the most consequential architecture questions, and the industry has swung from enthusiasm to caution. Many teams split too early and paid with complexity; others stayed with a tangled monolith too long. The **modular monolith** has become a popular middle path.

## Three options

| | Monolith | Modular monolith | Microservices |
|---|---|---|---|
| Deployment | One unit | One unit | Many independent units |
| Internal boundaries | Often weak | Strong, enforced modules with own data | Network boundaries |
| Communication | In-process calls | In-process calls through module APIs | Network calls (HTTP, gRPC, messages) |
| Data | One database, shared tables | One database, schema or tables per module | Database per service |
| Team independence | Low | Medium–high | High |
| Operational complexity | Low | Low | High (deployment, monitoring, networking) |
| Independent scaling | No | No (scale whole app) | Yes |
| Failure isolation | Low | Low | Higher (with resilience patterns) |

## The cost of distribution

Microservices turn in-process calls into network calls, which are slower, can fail, and need serialisation, authentication, retries, timeouts, monitoring and versioning. A rough comparison:

```python
calls_per_request = 12          # internal calls needed to build one page
in_process_ns = 100             # a function call with some work
network_ms = 2.0                # same-region RPC including serialisation (p50, optimistic)
p_fail = 0.001                  # chance a single network call fails

in_proc = calls_per_request * in_process_ns / 1e6
sequential = calls_per_request * network_ms
print(f"in-process: {in_proc:.4f} ms | sequential network calls: {sequential:.0f} ms")
print(f"probability at least one of {calls_per_request} calls fails: {1 - (1 - p_fail) ** calls_per_request:.2%}")
print(f"with 1M requests/day that's ≈ {1_000_000 * (1 - (1 - p_fail) ** calls_per_request):,.0f} requests needing retries or fallbacks")
```

```text
in-process: 0.0012 ms | sequential network calls: 24 ms
probability at least one of 12 calls fails: 1.19%
with 1M requests/day that's ≈ 11,934 requests needing retries or fallbacks
```

That overhead is worth it only when it buys something.

## When microservices pay off

- **Many teams** need to deliver independently (Conway's law, lesson 1.3).
- Parts have **very different scaling, availability or security** needs (video transcoding versus account settings).
- Parts need **different technology** (an ML service in Python, a low-latency gateway in Go).
- The organisation has **operational maturity**: CI/CD, observability, automated infrastructure, on-call.
- Domain **boundaries are well understood** (lesson 3.1); boundaries are expensive to move once they're network boundaries.

Fowler's "**Monolith First**": start with a well-structured monolith, learn the domain, and extract services where the need is clear.

## The modular monolith

A modular monolith has strong internal boundaries:

- modules aligned with business capabilities (catalogue, ordering, payments);
- each module exposes a **public API** and hides its internals;
- each owns its **data** (separate schemas or table prefixes; no cross-module joins);
- dependency rules are **enforced** by tools (lesson 3.2), and modules may communicate by in-process events.

It keeps operational simplicity while preparing for extraction: a well-separated module can become a service later.

## The distributed monolith

The worst outcome: services that must be **deployed together**, share a database, call each other synchronously in long chains, and change together for every feature. You pay the costs of distribution without the independence. Warning signs: lock-step releases, shared libraries containing domain models, one service's outage taking down everything, "integration environment" bottlenecks.

## Common mistakes

- **Splitting by technical layer** (a "database service", a "validation service").
- **Too many tiny services** for the number of teams.
- **Shared databases** between services.
- **Synchronous call chains** across many services for one user request.
- **Microservices before CI/CD and observability are in place.**

## Try it

A startup with 6 developers is building a B2B scheduling product and wants microservices "to scale later". What do you recommend?

Possible answer: a modular monolith: one deployable with modules for scheduling, customers, billing and notifications, each with its own schema and public API, enforced dependency rules and in-process domain events; one CI/CD pipeline and good observability. Revisit when there are several teams, clear scaling hotspots (for example notification sending) or different availability needs; then extract the module with the clearest boundary first, using the strangler approach (lesson 6.1).

## Summary

- Monoliths are simple but can tangle; modular monoliths add enforced internal boundaries; microservices add independent deployment and scaling at the cost of distribution.
- Microservices pay off with many teams, divergent needs, operational maturity and stable boundaries; otherwise start with a modular monolith.
- Avoid the distributed monolith: shared databases, lock-step releases and long synchronous chains.

## Key terms

- **Monolith:** An application deployed as a single unit.
- **Modular monolith:** A monolith with strong, enforced internal module boundaries.
- **Microservice:** An independently deployable service owning a business capability and its data.
- **Distributed monolith:** Services that can't change or deploy independently.
- **Monolith First:** Starting with a monolith and extracting services when justified.
