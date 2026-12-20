---
title: Anti-patterns and agile transformation
module: 6
position: 2
minutes: 25
objectives:
  - Recognise common agile anti-patterns
  - Introduce agile in an organisation step by step
  - Measure whether agility is improving outcomes
skills: [scrum-practice, kanban-flow-management]
sources:
  - title: "Scrum.org: Evidence-Based Management Guide"
    url: https://www.scrum.org/resources/evidence-based-management-guide
  - title: "John Kotter: Leading Change (8 steps)"
    url: https://www.kotterinc.com/methodology/8-steps/
  - title: "DORA: State of DevOps research"
    url: https://dora.dev/research/
---

## Why this matters

Many organisations say they're agile but see few benefits: they renamed meetings, bought a tool and kept old habits. Recognising anti-patterns helps you fix them in your own team, and knowing how change actually spreads helps you introduce agile ways of working without a painful, failed "transformation".

## Common anti-patterns

| Anti-pattern | Symptom | Better |
| --- | --- | --- |
| **Water-Scrum-fall** | Months of requirements up front, sprints only for coding, big release at the end | Involve users throughout; release increments |
| **Zombie Scrum** | All events happen but no working product, no stakeholder feedback, no improvement | Focus on value, feedback and real Sprint Goals |
| **Proxy Product Owner** | PO has no authority; decisions escalate | Empower one real Product Owner |
| **Scrum Master as admin or manager** | Books meetings or assigns tasks | Coaching and impediment removal |
| **Velocity as a target** | Inflated points, burnout | Use for forecasting only; measure outcomes |
| **Sprint commitments as contracts** | Overtime, cut quality | Forecast, adapt, protect the Definition of Done |
| **Too much WIP** | Many items started, few done | WIP limits, swarming |
| **"Hardening" sprints** | Quality pushed to the end | Quality in the DoD, CI, automated tests |
| **Agile only in IT** | Budgets, contracts, HR still plan-driven | Involve leadership, finance and HR |

## Introducing agile step by step

1. **Start with a real problem** ("releases take 3 months; customers wait") rather than "we must do Scrum".
2. **Pilot with one or two willing teams** that have a real product and an engaged Product Owner.
3. **Get leadership support** for the conditions teams need: stable cross-functional teams, empowered Product Owners, time for improvement, outcome-based goals.
4. **Train and coach** in the context of real work; communities of practice for Scrum Masters and Product Owners.
5. **Show results** (shorter lead times, happier customers) and share lessons.
6. **Expand gradually**, adapting practices to each team's work (Scrum for products, Kanban for support).
7. **Change the system around teams**: budgeting by product rather than project, contracts, performance reviews that reward teamwork.

Change models such as Kotter's 8 steps (create urgency, build a guiding coalition, form a vision, communicate, remove barriers, create short-term wins, build on change, anchor it in culture) describe the same journey.

## Measuring agility by outcomes

Measure whether work delivers more value, not whether ceremonies happen:

- **Evidence-Based Management** (Scrum.org): Current Value (customer satisfaction, revenue per employee), Unrealised Value, Time to Market (lead time, release frequency) and Ability to Innovate (share of time on new work vs maintenance, technical debt).
- **DORA metrics** for delivery performance.
- **Flow metrics** (cycle time, throughput).
- Team health and engagement surveys.

## Common mistakes

- **Mandating a framework top-down** without explaining why.
- **Measuring adoption** (number of teams "doing Scrum") instead of outcomes.
- **Ignoring leadership and organisational systems.**
- **Copying another company's model** without understanding it.

## Try it

A bank's IT department "went agile" a year ago: 30 Scrum teams, Jira everywhere, but release frequency is still quarterly and business managers complain nothing changed. Diagnose likely anti-patterns and propose three priority changes.

Possible answer: likely water-Scrum-fall (requirements and releases still plan-driven), proxy Product Owners without authority, component teams with many dependencies, and quality in hardening phases. Priorities: (1) invest in CI/CD and automated testing so releases can be frequent and safe; (2) empower real Product Owners from the business with one backlog per product; (3) measure and publish outcome metrics (lead time, deployment frequency, customer satisfaction) and fix the biggest bottleneck first.

## Summary

- Watch for anti-patterns: water-Scrum-fall, zombie Scrum, proxy POs, velocity targets, too much WIP, hardening sprints, agile only in IT.
- Introduce agile by solving real problems with pilot teams, leadership support, coaching and gradual expansion.
- Measure outcomes with Evidence-Based Management, DORA and flow metrics.

## Key terms

- **Anti-pattern:** A common practice that seems helpful but causes problems.
- **Water-Scrum-fall:** Agile in the middle, waterfall at both ends.
- **Zombie Scrum:** Scrum events without value or improvement.
- **Evidence-Based Management:** Measuring value and the ability to deliver it.
- **Pilot team:** A first team trying a new way of working.
