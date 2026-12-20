---
title: Choosing an approach
module: 1
position: 3
minutes: 25
objectives:
  - Use the Cynefin framework to judge complexity
  - Choose between Scrum, Kanban and hybrid approaches
  - Know when a plan-driven approach fits better
skills: [scrum-practice, kanban-flow-management]
sources:
  - title: "Snowden & Boone (2007): A Leader's Framework for Decision Making (Harvard Business Review)"
    url: https://hbr.org/2007/11/a-leaders-framework-for-decision-making
  - title: "The Kanban Guide"
    url: https://kanbanguides.org/
  - title: "PMI: Agile Practice Guide"
    url: https://www.pmi.org/standards/agile-practice-guide
---

## Why this matters

Agile isn't the best answer for every piece of work, and Scrum isn't the best agile answer for every team. Choosing the approach based on the nature of the work, rather than fashion, saves teams from frustration: support teams forced into sprints, or a well-defined data migration run as endless experiments.

## How complex is the work?

The **Cynefin** framework (Dave Snowden) sorts situations by how well cause and effect are understood:

| Domain | Cause and effect | Approach | Example |
| --- | --- | --- | --- |
| **Clear** (obvious) | Known to everyone | Sense → categorise → respond: follow best practice | Resetting passwords, installing a standard laptop |
| **Complicated** | Knowable by experts with analysis | Sense → analyse → respond: plan with experts | Migrating a database to a new server, tuning a network |
| **Complex** | Only visible in hindsight | Probe → sense → respond: experiment and adapt | A new product, a new user experience, a new market |
| **Chaotic** | No clear relationship; crisis | Act → sense → respond: stabilise first | A major production outage, a security breach |
| **Confused** (disorder) | Unclear which domain applies | Break the situation into parts | |

Agile shines in **complex** work. Clear work is best standardised and automated; complicated work can be planned by experts (still delivered incrementally where possible); chaos needs decisive action, then a move to another domain.

The **Stacey matrix** gives a similar view: the less agreement on requirements and the less certainty about technology, the more an iterative, empirical approach pays off.

## Scrum, Kanban or a mix?

| Situation | Suggestion |
| --- | --- |
| New product or feature with uncertain requirements; a stable team; stakeholders can review regularly | **Scrum** (sprints give rhythm, goals and regular reviews) |
| Continuous, unpredictable incoming work (support, operations, maintenance); varying sizes; urgent items | **Kanban** (flow, WIP limits, service classes) |
| A product team that finds sprint commitments artificial but wants planning rhythm | **Scrum with Kanban practices**, or Kanban with regular planning and review cadences |
| Small team, mostly one person's priorities, few dependencies | Lightweight Kanban |

## When plan-driven fits better

- Regulated, fixed-scope work with stable requirements (a defined hardware installation, a legally specified report format).
- Work with long lead times and contractual stage gates (building a data centre).
- Even then, use agile ideas where possible: incremental delivery, early testing, frequent feedback. **Hybrid** approaches (a plan for the overall project, agile teams for the software parts) are common and described in PMI's *Agile Practice Guide* and PMBOK.

## Fit to the organisation

Also consider: Is a Product Owner with real decision authority available? Can stakeholders review every few weeks? Is the team stable and cross-functional? Can the team release frequently? If not, address those constraints or choose a lighter approach first.

## Common mistakes

- **One method for all teams** regardless of work type.
- **Forcing sprints on support teams.**
- **Calling a fixed-scope, fixed-plan project "agile"** without feedback or adaptation.
- **Ignoring organisational constraints** that make Scrum fail (no Product Owner, no access to users).

## Try it

Classify these with Cynefin and suggest an approach: (a) building a recommendation feature nobody has tried before; (b) upgrading 200 laptops to a new OS version; (c) the website is down on Black Friday; (d) integrating a new payment provider with documented APIs.

Possible answer: (a) complex: Scrum with experiments and frequent user feedback; (b) clear: a checklist and automation (scripts, MDM), tracked on a simple board; (c) chaotic: act to restore service first (incident response), then analyse; (d) complicated: expert analysis and a plan, delivered in small, tested increments.

## Summary

- Cynefin and the Stacey matrix help judge complexity; agile shines in complex work.
- Scrum suits product work with uncertain requirements; Kanban suits continuous, varied incoming work; mixes are common.
- Plan-driven or hybrid approaches fit stable, regulated or long-lead-time work; check organisational fit.

## Key terms

- **Cynefin:** A framework for classifying situations by complexity.
- **Complex domain:** Cause and effect only clear in hindsight.
- **Stacey matrix:** Agreement vs certainty map for choosing approaches.
- **Hybrid approach:** Combining plan-driven and agile methods.
- **Empiricism:** Making decisions based on observation and experience.
