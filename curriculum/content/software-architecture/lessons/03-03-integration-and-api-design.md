---
title: Integration and API design
module: 3
position: 3
minutes: 30
objectives:
  - Choose synchronous or asynchronous integration
  - Design contracts and versioning
  - Use API gateways and backends for frontends
skills: [architecture-styles-patterns]
sources:
  - title: "Sam Newman: Backends For Frontends"
    url: https://samnewman.io/patterns/architectural/bff/
  - title: "Pact: consumer-driven contract testing"
    url: https://docs.pact.io/
  - title: "Martin Fowler: Tolerant Reader"
    url: https://martinfowler.com/bliki/TolerantReader.html
---

## Why this matters

Once a system has boundaries, the interfaces between them become its most important and most expensive-to-change parts. An internal function can be renamed in minutes; a public API used by mobile apps in the wild, partner systems or other teams can take months to change. Integration style and contract design determine coupling between teams.

## Synchronous or asynchronous?

| | Synchronous (HTTP/REST, gRPC, GraphQL) | Asynchronous (messages, events) |
|---|---|---|
| Caller waits | Yes | No |
| Temporal coupling | Both must be up at the same time | Producer and consumer independent in time |
| Consistency | Immediate answer | Eventual |
| Good for | Queries, user-facing requests needing an answer now | Notifications, workflows, load levelling, fan-out |
| Failure handling | Timeouts, retries, circuit breakers (lesson 4.2) | Retries, DLQs, idempotency |

A common pattern: synchronous for **queries** the user waits for, asynchronous for **side effects** and cross-context propagation.

## Contract design

- **Design from the consumer's needs** (outside-in), in the domain's language, hiding internal models.
- **Coarse-grained** operations ("place order") over chatty ones ("set field", "set field", "save").
- **Explicit contracts**: OpenAPI for HTTP, Protobuf for gRPC, AsyncAPI or schemas for events.
- **Idempotency keys** for operations clients may retry (payments, order creation).
- **Pagination, filtering and error formats** standardised across APIs.

## Versioning and evolution

Prefer **evolving compatibly** to versioning:

- **Add** fields and endpoints; don't remove or rename them; don't change meanings or types.
- Clients are **tolerant readers**: ignore unknown fields, use only what they need.
- When breaking changes are unavoidable, introduce a **new version** (`/v2/`, a new Protobuf package, a new event type), run both, announce deprecation with timelines (`Deprecation` and `Sunset` headers), and measure usage before removal.

```python
import json

v1_response = {"id": 1043, "status": "paid", "total": 4500}
v2_response = {"id": 1043, "status": "paid", "total": 4500, "currency": "RUB", "paid_at": "2026-12-20T10:15:00Z"}

def strict_reader(payload):                          # breaks on any change
    expected = {"id", "status", "total"}
    if set(payload) != expected: raise ValueError(f"unexpected fields: {sorted(set(payload) - expected)}")
    return payload["status"], payload["total"]

def tolerant_reader(payload):                        # uses only what it needs, defaults for optional data
    return payload["status"], payload["total"], payload.get("currency", "RUB")

for label, p in [("v1", v1_response), ("v2 (fields added)", v2_response)]:
    try: print(f"{label:18} strict: {strict_reader(p)}")
    except ValueError as e: print(f"{label:18} strict: FAILS ({e})")
    print(f"{'':18} tolerant: {tolerant_reader(p)}")
```

```text
v1                 strict: ('paid', 4500)
                   tolerant: ('paid', 4500, 'RUB')
v2 (fields added)  strict: FAILS (unexpected fields: ['currency', 'paid_at'])
                   tolerant: ('paid', 4500, 'RUB')
```

## Contract testing

**Consumer-driven contract tests** (Pact, Spring Cloud Contract) let each consumer publish the interactions it relies on; the provider's CI verifies them on every change. Breaking changes are caught before deployment, without slow end-to-end environments. For events, schema registries with compatibility rules (backward, forward, full) play a similar role.

## Gateways and BFFs

- An **API gateway** (Kong, NGINX, Envoy, cloud gateways) is a single entry point handling cross-cutting concerns: TLS, authentication, rate limiting, routing, request logging. Keep business logic out of it.
- A **backend for frontend (BFF)** is a small service per client type (web, mobile, partner API) that aggregates and shapes data for that client, owned by the client's team. It avoids one general-purpose API that fits nobody well, and keeps tokens server-side for browsers (as in the Secure Coding course).
- **GraphQL** can serve as a flexible aggregation layer, with care for authorisation per field and query cost limits.

## Common mistakes

- **Exposing internal database models** as APIs.
- **Chatty synchronous chains** between services for one request.
- **Breaking changes without versioning** or deprecation.
- **Strict readers** that fail on new fields.
- **Business logic in the API gateway.**

## Try it

The mobile app's order screen needs order details, delivery tracking and recommended products from three services, and it's slow on mobile networks. What would you propose?

Possible answer: a mobile BFF owned by the mobile team that calls the three services in parallel (with timeouts and graceful degradation: show the order even if recommendations fail), returns one compact response shaped for the screen, and caches recommendations briefly. Contracts between the BFF and services are covered by consumer-driven contract tests; the gateway in front handles authentication and rate limiting.

## Summary

- Use synchronous integration for queries needing immediate answers and asynchronous for side effects, workflows and decoupling in time.
- Design consumer-focused, coarse-grained, explicit contracts; evolve compatibly with tolerant readers; version only for unavoidable breaks.
- Catch breaking changes with contract tests and schema registries; use gateways for cross-cutting concerns and BFFs for client-specific needs.

## Key terms

- **Temporal coupling:** Needing both parties available at the same time.
- **Contract:** The agreed interface and behaviour between provider and consumer.
- **Tolerant reader:** A consumer that ignores unknown data.
- **Consumer-driven contract test:** Provider tests generated from consumers' expectations.
- **API gateway:** A single entry point for cross-cutting API concerns.
- **Backend for frontend (BFF):** A client-specific backend service.
