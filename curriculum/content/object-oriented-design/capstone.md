---
title: "Capstone: design and build a well-structured application core"
kind: capstone
submit: [link, text]
points: 100
minutes: 1800
---

## The brief

Design and implement the core of an application of your choice (a booking system, an inventory and order system, a learning platform's enrolment and grading, a ride-sharing pricing service) in an object-oriented language. Focus on design quality: the core should be fully testable without infrastructure, with at least one real adapter.

## Requirements

**Domain model (25 points)**

- Ubiquitous language glossary; value objects, entities and at least two aggregates with explicit invariants; domain events; UML class and sequence diagrams.

**Principles and patterns (30 points)**

- SOLID applied with justification; dependency inversion with ports owned by the core and adapters outside; a composition root.
- At least three patterns used where they solve real problems (for example strategy, decorator, command, state, factory, observer), with a note on alternatives you rejected.

**Quality (25 points)**

- Unit tests for domain and use cases with fakes; integration tests for at least one adapter (database or external API).
- Contracts and a consistent error-handling design with translation at boundaries.

**Evolution (10 points)**

- Implement a requirements change provided midway (choose one: a new pricing rule, a new notification channel, a new state in a lifecycle) and report how many files changed and why.

**Design report (10 points)**

- A 2–3 page report explaining key decisions, trade-offs and remaining design debt.

## What to hand in

A link to the repository and a text submission with diagrams, the design report and the change report.

## How it's graded

| Criterion | Points |
| --- | --- |
| Domain model | 25 |
| Principles and patterns | 30 |
| Quality: tests and errors | 25 |
| Evolution | 10 |
| Design report | 10 |
