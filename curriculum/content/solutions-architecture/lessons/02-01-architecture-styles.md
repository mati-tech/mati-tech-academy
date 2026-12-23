---
title: Architecture styles
module: 2
position: 1
minutes: 35
objectives:
  - Compare monoliths, modular monoliths, microservices and event-driven designs
  - Match styles to team and domain
  - Avoid distributed-monolith traps
skills: [solution-requirements-design, solution-quality-tradeoffs]
sources:
  - title: "Martin Fowler: Microservices"
    url: https://martinfowler.com/articles/microservices.html
  - title: "Martin Fowler: MonolithFirst"
    url: https://martinfowler.com/bliki/MonolithFirst.html
  - title: "Microsoft: Architecture styles (Azure Architecture Center)"
    url: https://learn.microsoft.com/en-us/azure/architecture/guide/architecture-styles/
---

## Why this matters

The overall style of a solution (one deployable application, many services, events flowing between components) shapes how fast teams can deliver, how it scales, how it fails and what it costs to run. Fashion often drives the choice ("everyone does microservices"), and the wrong style for the team and domain is one of the most expensive mistakes in software, because it's a one-way door.

## The main styles

| Style | Shape | Strengths | Costs |
|---|---|---|---|
| **Monolith** | One deployable unit, one database | Simple to build, test, deploy and debug; fast in-process calls; easy transactions | Grows into a tangle without discipline; whole app scales and deploys together |
| **Modular monolith** | One deployable, strict internal modules with clear interfaces and separate data ownership | Most monolith benefits plus clear boundaries; a stepping stone to services | Needs discipline (enforced module rules) |
| **Microservices** | Many small services, each owning its data, deployed independently | Independent deployment and scaling per team; technology freedom; fault isolation | Distributed systems complexity: network failures, eventual consistency, observability, platform cost |
| **Event-driven** | Components publish and react to events via a broker | Loose coupling, easy to add consumers, good for async workflows and integration | Harder to follow flows; ordering, duplicates and schema evolution to manage |
| **Serverless** | Functions and managed services, pay per use | No servers to manage, scales to zero, fast to start | Cold starts, vendor lock-in, limits on duration, distributed debugging |
| **Layered / n-tier** | Presentation, business, data layers | Familiar, clear separation | Can become a "big ball of mud" with leaky layers |

Most real solutions mix styles: a modular monolith for the core, event-driven integration with other systems, serverless functions for occasional jobs.

## Matching style to context

- **Team size and structure** (Conway's law: systems mirror the communication structure of the organisation). One team of 6 rarely benefits from 15 microservices; 10 teams on one codebase may need service boundaries.
- **Domain understanding**: boundaries drawn too early in a poorly understood domain end up wrong and are expensive to move across services. Domain-driven design's **bounded contexts** help find good boundaries.
- **Scaling profile**: if one part needs 50× the capacity of the rest (image processing, search), it may justify a separate service.
- **Operational maturity**: microservices need CI/CD, observability, automated infrastructure and on-call practices.
- **Change cadence**: independent deployment matters when teams release daily and step on each other.

Hence the common advice: **start with a well-structured modular monolith**, and extract services when there's a clear reason. Shopify, for example, has publicly described running one of the largest Ruby on Rails monoliths in a modular way.

## The distributed monolith

The worst of both worlds: many services that must be deployed together, share a database, or call each other synchronously in long chains. Symptoms: one change touches five services; an outage in one service takes down everything; nobody can run the system locally. Causes: boundaries along technical layers ("UI service", "database service") instead of business capabilities; shared databases; chatty synchronous calls. Fix by aligning services to business capabilities with their own data, using asynchronous events where immediate consistency isn't needed, and merging services that always change together.

## Common mistakes

- **Microservices for a small team and a young product.**
- **Services sharing one database.**
- **Long synchronous call chains** (each adding latency and failure probability; lesson 3.3).
- **No platform investment** (CI/CD, observability) before splitting.
- **Monoliths without internal boundaries**, which become impossible to split later.

## Try it

A start-up with 8 developers is building a B2B invoicing product and asks whether to start with microservices "to be ready for scale". What do you recommend?

Possible answer: a modular monolith with clear modules (customers, invoices, payments, notifications, reporting), each owning its tables and exposing internal interfaces, enforced by architecture tests; one deployment pipeline; asynchronous jobs for emails and PDF generation; a managed database with read replicas for reporting when needed. Revisit when teams multiply, deployment conflicts appear, or one module's scaling needs diverge; the module boundaries make extraction feasible. Record this as an ADR with those revisit triggers.

## Summary

- Styles (monolith, modular monolith, microservices, event-driven, serverless, layered) trade simplicity against independence and flexibility.
- Choose by team structure, domain understanding, scaling profile, operational maturity and change cadence; a modular monolith is often the best start.
- Avoid distributed monoliths: align services with business capabilities and their own data, and avoid long synchronous chains.

## Key terms

- **Monolith:** A single deployable application.
- **Modular monolith:** A monolith with strict internal module boundaries.
- **Microservices:** Independently deployable services owning their data.
- **Event-driven architecture:** Components communicating through events.
- **Conway's law:** Systems mirror the organisation's communication structure.
- **Distributed monolith:** Services so coupled they behave like one system.
