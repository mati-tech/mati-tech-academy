---
title: The architect's role
module: 6
position: 2
minutes: 25
objectives:
  - Communicate architecture to different audiences
  - Govern without bottlenecks
  - Grow architecture skills in teams
skills: [architecture-documentation-decisions]
sources:
  - title: "Martin Fowler: Who Needs an Architect?"
    url: https://martinfowler.com/ieeeSoftware/whoNeedsArchitect.pdf
  - title: "Gregor Hohpe: The Software Architect Elevator"
    url: https://architectelevator.com/
  - title: "Thoughtworks Technology Radar"
    url: https://www.thoughtworks.com/radar
---

## Why this matters

Technical skill alone doesn't make architecture work. Decisions must be understood and accepted by teams, explained to managers in business terms, and kept consistent across a growing organisation, without the architect becoming a bottleneck who approves every change. Much of the architect's job is communication, facilitation and building other people's capability.

## Riding the architect elevator

Gregor Hohpe's metaphor: architects move between the **penthouse** (executives, strategy, budgets) and the **engine room** (code, infrastructure), translating in both directions:

- To executives: options, risks and costs in business terms ("moving to a modular monolith reduces release coordination from 2 days to 2 hours per release").
- To developers: the reasons and constraints behind decisions, and the freedom they have within them.
- To operations, security and compliance: how quality requirements are met and verified.

Tailor artefacts to the audience: a one-page decision summary for leadership, C4 diagrams and ADRs for engineers, runbooks and SLOs for operators.

## Governance without bottlenecks

- **Principles and guardrails** instead of approvals: a few clear principles ("services own their data", "events through the outbox") and paved roads (templates, platform services) that make the right thing easy.
- **Fitness functions** in CI enforce rules automatically (lesson 5.3).
- **Lightweight review**: ADRs as pull requests reviewed by affected teams; an **architecture advice process** (anyone can make a decision after seeking advice from those affected and from experts) rather than a review board that blocks.
- **Technology radar**: an internal list of technologies to adopt, trial, assess or hold, updated regularly, so teams have guidance without central approval.
- **Communities of practice** and architecture guilds for sharing patterns across teams.

## Staying effective

- Stay **hands-on**: prototype, review code, pair occasionally, join incident reviews. Architects who never touch code lose credibility and realism.
- **Listen first**: understand constraints and history before proposing change.
- **Make trade-offs explicit** and admit uncertainty; prefer experiments to long debates.
- **Measure outcomes** (lead time, deployment frequency, change failure rate, time to restore: the DORA metrics; incident trends; cost), not diagrams produced.

## Growing architecture skills

Architecture is a team sport. Spread it by involving developers in decisions, running katas and design reviews, writing ADRs together, rotating "architecture owner" duties for components, and mentoring. The goal is an organisation where many people make good structural decisions, with architects as enablers.

## Common mistakes

- **Ivory tower**: decisions handed down without context or feedback.
- **Approval bottlenecks** that slow every team.
- **Technology-centric communication** to business stakeholders.
- **Losing touch with code** and operations.
- **Being the only person who understands the architecture.**

## Try it

Leadership asks you to justify six months of work to break up a monolith. Outline your one-page summary.

Possible answer: the problem in business terms (feature lead time 6 weeks, releases weekly with 2-day coordination, two major incidents from unrelated changes this year); the proposal (modularise into five domain modules with enforced boundaries, then extract notifications and search as services), as incremental steps with value at each; expected outcomes and metrics (lead time to 2 weeks, independent releases per team, incident reduction), costs (people, time, a modest platform investment), risks and mitigations (strangler approach, ability to stop after any phase), and the decision needed.

## Summary

- Architects translate between business strategy and technical reality, tailoring communication to each audience.
- Govern with principles, paved roads, fitness functions, advice processes and technology radars rather than approval boards.
- Stay hands-on, measure outcomes, and grow architecture skills across teams.

## Key terms

- **Architect elevator:** Moving between strategy and implementation levels to connect them.
- **Guardrails / paved road:** Constraints and supported paths that make good choices easy.
- **Advice process:** Decentralised decision-making after seeking advice from affected people.
- **Technology radar:** A curated, periodically updated view of technology recommendations.
- **DORA metrics:** Lead time, deployment frequency, change failure rate and time to restore.
