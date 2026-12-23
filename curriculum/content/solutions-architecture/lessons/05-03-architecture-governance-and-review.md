---
title: Architecture governance and review
module: 5
position: 3
minutes: 30
objectives:
  - Run lightweight architecture reviews
  - Use principles and reference architectures
  - Align solutions with enterprise roadmaps
skills: [solution-communication-governance]
sources:
  - title: "The Open Group: TOGAF architecture governance"
    url: https://www.opengroup.org/togaf
  - title: "Thoughtworks Technology Radar"
    url: https://www.thoughtworks.com/radar
  - title: "Martin Fowler: Scaling the practice of architecture, conversationally"
    url: https://martinfowler.com/articles/scaling-architecture-conversationally.html
---

## Why this matters

In organisations with many teams and projects, uncoordinated solutions create a costly mess: ten different databases, three integration platforms, duplicated customer data, unsupported technologies. Heavy governance (architecture boards that approve everything after months) slows delivery and gets bypassed. Effective governance is **lightweight, early and advisory by default**, with a few firm guardrails.

## Instruments of governance

- **Architecture principles**: short statements guiding decisions, each with rationale and implications, such as "Buy for commodity, build for differentiation", "Data has one system of record", "APIs first: every capability exposed through documented APIs", "Security and privacy by design", "Prefer managed services over self-run infrastructure".
- **Technology standards and radar**: which technologies to adopt, trial, assess or hold (like the Thoughtworks Technology Radar), so teams know defaults and how to propose new ones.
- **Reference architectures and paved roads**: proven blueprints (a standard web application stack, an integration pattern, a data pipeline) teams can reuse.
- **Architecture review**: a conversation about significant designs before they're hard to change.
- **Roadmaps**: target state and transition plans from enterprise architecture, so solutions move the organisation in the right direction.

## A lightweight review

Reviews should be fast and useful to the team. A simple approach:

1. **Trigger by risk**: new systems, new technologies, significant integrations, sensitive data, high cost; small changes need no review.
2. **Short pack**: context and container diagrams, key quality scenarios, ADRs for main decisions, risks and open questions.
3. **Conversation**, not a trial: 45–60 minutes with peers, security, operations and data representatives; focus on the top quality scenarios and one-way doors.
4. **Outcome**: endorsed, endorsed with recommendations, or (rarely) changes required before proceeding, with reasons recorded.
5. **Follow-up** at key milestones, not only at the start.

Variants such as the **architecture advice process** (anyone may make a decision after consulting those affected and experts) scale decision-making while keeping it informed.

## Aligning with the enterprise

Check each solution against principles, standards and roadmaps: does it reuse shared capabilities (identity, integration platform, data platform) instead of building new ones? Does it retire or replace something per the roadmap? Does it add a technology that will need support for years? Exceptions are allowed when justified, recorded as ADRs and fed back: if many teams need an exception, the standard probably needs updating.

## Common mistakes

- **Approval gates at the end**, when changes are expensive.
- **Reviewing everything**, including trivial changes.
- **Principles nobody can apply** ("we value excellence").
- **Standards without a path to change them.**
- **Governance as policing** instead of help.

## Try it

Write three architecture principles for a mid-sized retailer, each with rationale and implications.

Possible answer: (1) "Customer data has one system of record (the CRM)": rationale: consistent customer view, privacy compliance; implications: other systems reference CRM IDs, no local customer masters, integration via CRM APIs/events. (2) "Buy for commodity, build for differentiation": rationale: focus scarce engineers on what wins customers; implications: SaaS for HR, finance, ticketing; in-house only for pricing, recommendations and the digital storefront. (3) "Events for integration between domains": rationale: loose coupling, resilience; implications: domain events published on the shared broker with schemas in the registry; synchronous APIs only for queries needing immediate answers.

## Summary

- Govern with principles, technology standards, reference architectures and roadmaps that guide rather than block.
- Run lightweight, risk-triggered reviews early, focused on quality scenarios and one-way doors, with recorded outcomes and follow-up.
- Align solutions with enterprise capabilities and roadmaps; handle exceptions transparently and evolve standards.

## Key terms

- **Architecture principle:** A guiding statement with rationale and implications.
- **Technology radar:** A view of technologies to adopt, trial, assess or hold.
- **Reference architecture:** A reusable blueprint for a common solution type.
- **Architecture review:** A structured discussion of a significant design.
- **Advice process:** Decentralised decision-making after consulting affected people and experts.
