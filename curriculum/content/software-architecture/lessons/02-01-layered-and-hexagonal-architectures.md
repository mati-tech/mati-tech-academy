---
title: Layered and hexagonal architectures
module: 2
position: 1
minutes: 30
objectives:
  - Structure applications in layers
  - Apply ports and adapters
  - Recognise clean and onion variants
skills: [architecture-styles-patterns]
sources:
  - title: "Alistair Cockburn: Hexagonal architecture"
    url: https://alistair.cockburn.us/hexagonal-architecture/
  - title: "Robert C. Martin: The Clean Architecture"
    url: https://blog.cleancoder.com/uncle-bob/2012/08/13/the-clean-architecture.html
  - title: "Martin Fowler: Presentation Domain Data Layering"
    url: https://martinfowler.com/bliki/PresentationDomainDataLayering.html
---

## Why this matters

Inside a single deployable application, the first structural decision is how to organise code so business rules don't get tangled with frameworks, databases and user interfaces. Layered and hexagonal architectures are the two most common answers, and they apply whether the application is a monolith or one microservice among many.

## Layered architecture

The classic **layered** (n-tier) style separates:

```text
  Presentation   (web controllers, views, API endpoints)
       │
  Application    (use cases, orchestration, transactions)
       │
  Domain         (business rules, entities)
       │
  Infrastructure / Data access (database, external services)
```

Each layer depends only on the layer below. Benefits: familiar, simple, separates concerns. Risks:

- **Business logic leaks** into controllers or SQL.
- The domain **depends on the database layer**, so changing storage or testing without a database is hard.
- **Sinkhole anti-pattern**: requests pass through layers that add nothing.
- Organising **by technical layer** (`controllers/`, `services/`, `repositories/`) scatters one feature across folders; consider packaging **by feature** within layers.

Layers can be **closed** (you must go through each) or **open** (some may be skipped); be explicit about which.

## Hexagonal architecture (ports and adapters)

Alistair Cockburn's **hexagonal architecture** puts the application core in the centre and everything else outside:

```text
        [REST controller]   [CLI]   [message consumer]        ← driving (primary) adapters
                 \            |            /
                  ▼           ▼           ▼
            ┌──────── inbound ports (use cases) ────────┐
            │          APPLICATION + DOMAIN              │
            └──────── outbound ports (interfaces) ───────┘
                  ▲           ▲           ▲
                 /            |            \
    [PostgreSQL repository] [payment API client] [email sender]  ← driven (secondary) adapters
```

- **Ports** are interfaces owned by the core: inbound (what the app offers: `EnrolStudent`) and outbound (what it needs: `EnrolmentRepository`, `PaymentGateway`).
- **Adapters** implement them for technologies.
- **Dependencies point inwards**: the core imports nothing from frameworks or drivers (dependency inversion, as in the Object-Oriented Design course).

Benefits: the core is testable without infrastructure, technology can be swapped, and several entry points (HTTP, CLI, events) share the same use cases.

## Clean and onion architecture

**Onion** (Jeffrey Palermo) and **Clean Architecture** (Robert C. Martin) are variations with concentric rings (entities, use cases, interface adapters, frameworks) and the same **dependency rule**: source code dependencies point only inwards. Differences are mostly naming.

## Choosing

| Situation | Suggestion |
|---|---|
| Simple CRUD app with little logic | Simple layering (or the framework's conventions) is enough |
| Rich business rules, long-lived system | Hexagonal/clean core with adapters |
| Many integrations or entry points | Hexagonal, so each is an adapter |
| Small scripts, prototypes | Don't over-structure |

Avoid **ceremony for its own sake**: four layers and mappers for an app that stores forms adds cost without benefit.

## Common mistakes

- **Domain objects importing ORM or framework classes.**
- **Anaemic domain** with all logic in "service" classes that are really transaction scripts.
- **Layer skipping** without rules, creating hidden dependencies.
- **Mapping layers everywhere** for trivial data.
- **Unenforced rules**: the structure decays unless checked (lesson 5.3).

## Try it

A Django app has business rules for course enrolment spread across views, model `save()` methods and signals. How would you move towards a hexagonal structure without a rewrite?

Possible answer: create an `enrolment` core package with a use case (`EnrolStudent`) and domain rules (capacity, prerequisites, deadlines) in plain Python; define outbound ports (`EnrolmentRepository`, `PaymentGateway`, `Notifier`); implement adapters using the Django ORM and existing services; make views call the use case and translate results to HTTP; move rules out of `save()` and signals one at a time with tests; add an import rule so the core never imports `django`.

## Summary

- Layered architecture separates presentation, application, domain and data; it's simple but can couple the domain to infrastructure.
- Hexagonal (ports and adapters), onion and clean architectures put the core at the centre with dependencies pointing inwards.
- Choose the level of structure that matches the logic's complexity, and enforce the rules.

## Key terms

- **Layered architecture:** Code organised into layers with downward dependencies.
- **Hexagonal architecture:** A core surrounded by adapters connected through ports.
- **Port:** An interface owned by the application core.
- **Adapter:** A technology-specific implementation of a port.
- **Dependency rule:** Source dependencies point inwards towards the core.
- **Sinkhole anti-pattern:** Layers that only pass requests through.
