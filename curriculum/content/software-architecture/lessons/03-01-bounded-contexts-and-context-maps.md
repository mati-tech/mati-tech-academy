---
title: Bounded contexts and context maps
module: 3
position: 1
minutes: 35
objectives:
  - Find bounded contexts with domain experts
  - Draw context maps
  - Choose integration relationships
skills: [architecture-styles-patterns]
sources:
  - title: "Martin Fowler: Bounded Context"
    url: https://martinfowler.com/bliki/BoundedContext.html
  - title: "DDD Crew: Context Mapping"
    url: https://github.com/ddd-crew/context-mapping
  - title: "EventStorming (Alberto Brandolini)"
    url: https://www.eventstorming.com/
---

## Why this matters

The most important architecture decision in a growing system is **where the boundaries are**. Draw them in the wrong place and every feature crosses several modules or services and teams. Domain-driven design's **strategic** tools (bounded contexts, subdomains and context maps) find boundaries in the business itself, which tends to be more stable than technology.

## Subdomains

Split the business into **subdomains**:

- **Core**: what differentiates you and deserves your best people (for an online school, perhaps adaptive learning paths and assessment).
- **Supporting**: necessary and specific to you, but not differentiating (course catalogue administration).
- **Generic**: solved problems you should buy or reuse (payments, email, identity).

This tells you where to invest custom design and where to integrate a product.

## Bounded contexts

A **bounded context** is a boundary within which a model and its language are consistent. The word "course" may mean a *catalogue entry* with descriptions and prices in Catalogue, a *run* with dates, capacity and enrolments in Enrolment, and a *set of lessons and quizzes* in Learning. Forcing one `Course` class to serve all three creates a bloated, contested model; separate contexts let each keep its own model, linked by IDs and translation.

Heuristics for finding contexts:

- Different **language** or meanings for the same word.
- Different **experts** or departments.
- Different **rates of change** and different **rules**.
- Clusters of events and commands in an **EventStorming** workshop (stick domain events in time order on a wall with experts, then group them).

A bounded context is a good candidate for a module in a modular monolith or for one or a few services, owned by one team.

## Context maps

A **context map** shows contexts and the relationships between them:

| Relationship | Meaning |
|---|---|
| **Partnership** | Two teams coordinate closely and succeed or fail together |
| **Shared kernel** | A small shared model both depend on (keep it tiny) |
| **Customer–supplier** | Upstream supplier considers the downstream customer's needs |
| **Conformist** | Downstream simply adopts the upstream model (e.g. a dominant vendor's API) |
| **Anticorruption layer (ACL)** | Downstream translates the upstream model into its own, protecting its model |
| **Open host service / published language** | Upstream offers a well-documented API and format for many consumers |
| **Separate ways** | No integration; duplicate instead |

```text
                       [Identity] (generic, bought: Keycloak)  -- OHS/PL -->  all contexts
[Catalogue] --customer/supplier--> [Enrolment] --events--> [Learning] (core)
                                        |                        |
                                        v                        v
                                  [Billing] --ACL--> [Payment provider] (conformist to its API? no: ACL)
                                        |
                                        v
                                  [Notifications] (generic)
```

Here Billing protects its model with an **anticorruption layer** around the external payment provider: provider-specific statuses and fields are translated into Billing's own `Payment` concepts, so changing providers doesn't ripple inward.

## From contexts to architecture

- Each context gets **one owning team**, its own **data**, and a clear **API or event contract**.
- Integrate mostly through **events and published APIs**, not shared tables.
- Use **ACLs** at boundaries with legacy systems and external vendors.
- Revisit boundaries as understanding grows; moving a module boundary in a monolith is far cheaper than moving a service boundary.

## Common mistakes

- **One enterprise-wide model** ("canonical data model") for everything.
- **Boundaries by technical layer or by entity** ("customer service", "product service") instead of by business capability and language.
- **Large shared kernels** that couple teams.
- **No ACL** around legacy or vendor systems, letting their models leak everywhere.
- **Drawing boundaries without domain experts.**

## Try it

A clinic group's system covers booking appointments, medical records, billing insurers, staff rotas and patient reminders. Propose bounded contexts and two relationships.

Possible answer: contexts: Scheduling (appointments, slots), Clinical Records (core: diagnoses, notes, prescriptions), Billing and Insurance, Workforce (rotas, staff qualifications), Patient Communication (generic: reminders), plus Identity (generic). Relationships: Scheduling is customer of Workforce (needs who's available when; Workforce publishes rota events); Billing uses an anticorruption layer to translate each insurer's claim formats into its own model; Patient Communication subscribes to `AppointmentBooked` events from Scheduling.

## Summary

- Classify subdomains as core, supporting or generic to decide where to invest.
- Bounded contexts keep one consistent model and language each; find them by language, experts, rules and EventStorming.
- Context maps describe relationships (customer–supplier, conformist, ACL, open host...) and guide ownership, data and integration.

## Key terms

- **Strategic DDD:** Domain-driven design techniques for boundaries and relationships.
- **Subdomain:** A part of the business domain (core, supporting, generic).
- **Bounded context:** A boundary with a single consistent model and language.
- **Context map:** A diagram of contexts and their relationships.
- **Anticorruption layer:** A translation layer protecting a model from another.
- **EventStorming:** A workshop technique mapping domain events with experts.
