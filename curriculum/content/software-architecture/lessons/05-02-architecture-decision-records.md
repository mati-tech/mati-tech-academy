---
title: Architecture decision records
module: 5
position: 2
minutes: 30
objectives:
  - Write ADRs
  - Capture options and consequences
  - Manage the decision log
skills: [architecture-documentation-decisions]
sources:
  - title: "Michael Nygard: Documenting Architecture Decisions"
    url: https://cognitect.com/blog/2011/11/15/documenting-architecture-decisions
  - title: "ADR GitHub organisation: templates and tools"
    url: https://adr.github.io/
  - title: "MADR: Markdown Architectural Decision Records"
    url: https://adr.github.io/madr/
---

## Why this matters

"Why did we choose MongoDB?" "Why is billing a separate service?" Months later, nobody remembers, and teams either blindly keep a decision whose reasons no longer apply or reverse one without knowing what problem it solved. An **architecture decision record** (ADR) is a short document capturing one significant decision, its context and its consequences, kept with the code.

## What an ADR contains

Michael Nygard's original format, still widely used:

- **Title**: a short noun phrase with a number ("ADR-0007: Use the transactional outbox for domain events").
- **Status**: proposed, accepted, deprecated, superseded by ADR-00xx.
- **Context**: the forces at play: requirements, constraints, quality attribute scenarios, assumptions.
- **Decision**: what we decided, in active voice ("We will...").
- **Consequences**: what becomes easier and harder, risks, follow-up work.

MADR adds **considered options** with pros and cons, and decision drivers.

## Example

```text
# ADR-0007: Publish domain events with a transactional outbox

Status: Accepted (2026-12-10)
Deciders: platform and enrolment teams

## Context
Enrolment, billing and notifications react to each other's events. Today services write to
PostgreSQL and then publish to RabbitMQ separately; crashes between the two steps have caused
missing welcome emails and one double refund (incident 2026-11-28). Throughput is under 50 events/s.
Drivers: no lost events, no new infrastructure to operate, simple for teams to adopt.

## Considered options
1. Keep dual writes, add retries                → still loses events on crashes
2. Transactional outbox with a polling relay   → simple, uses existing PostgreSQL
3. Outbox with Debezium change data capture    → lower latency, but Kafka Connect to operate
4. Event sourcing                              → large change in programming model

## Decision
We will use option 2: each service writes events to an `outbox` table in the same transaction
as its state change; a shared relay library publishes unsent rows every second. Consumers must be
idempotent using the event ID.

## Consequences
+ No lost or phantom events; no new infrastructure.
+ Event IDs enable idempotent consumers and tracing.
- Up to ~1 s extra latency; polling adds small database load.
- Outbox tables need cleanup (retention 7 days).
Follow-up: relay library (ENR-412), consumer idempotency checks (NOT-98). Revisit if > 500 events/s (consider option 3).
```

## Managing the log

- Store ADRs in the repository (`docs/adr/0007-transactional-outbox.md`), numbered and **immutable** once accepted; to change a decision, write a new ADR that **supersedes** the old one.
- Write ADRs for **significant** decisions: hard to reverse, affecting several teams, or chosen among real alternatives. Not for every library bump.
- Review proposed ADRs like code (pull requests) with the affected teams; this is lightweight architecture governance.
- Link ADRs from diagrams, READMEs and code comments where relevant.
- Tools: `adr-tools`, Log4brains, or just Markdown templates.

## Good decision-making

- Start from **quality attribute scenarios and constraints**, not preferences.
- Consider **at least two real options**, including "do nothing" or "the simplest thing".
- Prefer **reversible** decisions and **experiments** (spikes, prototypes) when uncertainty is high.
- Record **assumptions** and the conditions under which you'd revisit ("if traffic exceeds...").
- Decide at the **last responsible moment**, but don't let indecision become a decision by default.

## Common mistakes

- **No record at all**, or decisions buried in chat and meeting notes.
- **ADRs written after the fact** to justify a choice, without real options.
- **Editing accepted ADRs** instead of superseding them.
- **Too many trivial ADRs**, so important ones are lost.
- **Missing consequences**, especially the negative ones.

## Try it

Write the context and decision sections of an ADR for choosing between a modular monolith and microservices for a new product with two teams.

Possible answer: Context: two teams of five, new domain with unclear boundaries, need to ship an MVP in four months, limited operations experience, expected load a few hundred requests per second; drivers: speed of delivery, ability to split later, low operational burden. Decision: "We will build a modular monolith with modules for scheduling, customers and billing, each with its own schema and public API, enforced by import-linter rules and in-process events; we will revisit extraction when a module needs independent scaling or a third team joins." Consequences would note single deployment coordination and the need for discipline in module boundaries.

## Summary

- ADRs record one significant decision with context, decision and consequences (plus options in MADR).
- Keep them in the repository, numbered and immutable, superseding rather than editing; review them like code.
- Base decisions on scenarios and constraints, consider real options, prefer reversibility and record when to revisit.

## Key terms

- **ADR:** Architecture decision record.
- **Status (ADR):** Proposed, accepted, deprecated or superseded.
- **Supersede:** Replace an earlier decision with a new ADR.
- **Decision driver:** A force influencing a decision.
- **MADR:** A Markdown ADR template with options and drivers.
