---
title: What software architecture is
module: 1
position: 1
minutes: 25
preview: true
objectives:
  - Define architecture and architectural decisions
  - Distinguish architecture from design
  - Describe the architect's responsibilities
skills: [architecture-quality-tradeoffs]
sources:
  - title: "Martin Fowler: Software Architecture Guide"
    url: https://martinfowler.com/architecture/
  - title: "Wikipedia: ISO/IEC/IEEE 42010"
    url: https://en.wikipedia.org/wiki/ISO/IEC_42010
  - title: "Wikipedia: Software architecture"
    url: https://en.wikipedia.org/wiki/Software_architecture
---

## Why this matters

Every system has an architecture, whether anyone chose it deliberately or not. The architecture decides how easy it is to add features, how the system behaves under load or failure, how many teams can work on it in parallel, and what it costs to run. Bad architectural decisions are expensive precisely because they're hard to change later.

## Definitions

There's no single definition, but the useful ones agree:

- **Structure**: "the fundamental concepts or properties of a system in its environment embodied in its elements, relationships, and in the principles of its design and evolution" (ISO/IEC/IEEE 42010).
- **Significant decisions**: "the decisions you wish you could get right early" or "the stuff that's hard to change" (Ralph Johnson, quoted by Martin Fowler).
- **Shared understanding**: what the expert developers on a project agree are the important parts of the system.

So architecture covers the **elements** (services, modules, data stores), their **relationships** (who calls whom, through which interfaces), the **principles** behind them (e.g. "each service owns its data"), and the **decisions** with their reasons.

## Architecture versus design

The line is blurry; a practical test is **cost of change and scope of impact**:

| Usually architecture | Usually design |
|---|---|
| Monolith or services; where boundaries are | Class structure inside a module |
| Sync or async communication between parts | Which design pattern a module uses |
| Database technology and data ownership | Table indexes for a query |
| Deployment model (cloud, on-premises, edge) | Function names, local algorithms |
| Cross-cutting approaches: security, observability, error handling | Specific error messages |

Architecture sets the constraints within which design happens. Architecture is not only big up-front planning: in agile teams it **evolves**, with the important decisions made deliberately and at the last responsible moment.

## Architecture characteristics

Requirements say **what** the system does (functional requirements). Architecture is shaped mostly by **how well** it must do it: performance, scalability, availability, security, modifiability, deployability, testability, cost (the next lesson). Two systems with identical features, one for 100 internal users and one for 10 million customers, need very different architectures.

## What architects do

Whether it's a dedicated role or shared among senior engineers:

- understand business goals and constraints, and turn them into quality attribute requirements;
- make and document significant decisions and their trade-offs (ADRs, module 5);
- define structure, boundaries and principles;
- communicate the architecture to developers, operators, managers and other stakeholders;
- check that the system conforms (reviews, fitness functions) and evolve it as needs change;
- stay hands-on enough to know what is realistic (many architects still code, review and prototype).

## Common mistakes

- **Choosing technology first** (microservices, Kafka, Kubernetes) before understanding requirements.
- **Ivory-tower architecture** disconnected from code and teams.
- **No architecture at all**: accidental structure that grows into a "big ball of mud".
- **Undocumented decisions**, so nobody knows why things are the way they are.
- **Treating architecture as fixed** instead of evolving it.

## Try it

For a small online school (courses, enrolments, payments, video lessons), name three decisions you'd call architectural and two you'd call design.

Possible answer: architectural: a modular monolith versus separate services; using a third-party video platform versus hosting and transcoding video ourselves; synchronous payment confirmation versus asynchronous webhooks with an order state machine (and data ownership between payments and enrolments). Design: the class structure of the discount calculation; the database index for listing a student's courses.

## Summary

- Architecture is the fundamental structure of a system, its principles and the significant, hard-to-change decisions.
- The difference from design is mainly scope and cost of change; architecture constrains design and evolves over time.
- Architects turn goals into quality requirements, make and document trade-offs, communicate and keep the system on course.

## Key terms

- **Software architecture:** The fundamental structure of a system and the significant decisions about it.
- **Architectural decision:** A choice with broad impact and high cost of change.
- **Architecture characteristic (quality attribute):** A non-functional property such as availability or modifiability.
- **Big ball of mud:** A system without recognisable structure.
- **Last responsible moment:** Delaying a decision until not deciding would remove an important option.
