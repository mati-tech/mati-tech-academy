---
title: Scaling agile
module: 6
position: 1
minutes: 30
objectives:
  - Coordinate several teams on one product
  - Compare Nexus, LeSS, Scrum@Scale and SAFe
  - Reduce dependencies with team design
skills: [scrum-practice]
sources:
  - title: "Scrum.org: The Nexus Guide"
    url: https://www.scrum.org/resources/nexus-guide
  - title: "LeSS: Large-Scale Scrum"
    url: https://less.works/
  - title: "Skelton & Pais: Team Topologies"
    url: https://teamtopologies.com/
---

## Why this matters

One Scrum team of 7 can't build a banking platform. When 5, 20 or 100 people work on one product, teams need to share a backlog, integrate their work and manage dependencies without drowning in coordination meetings. Scaling frameworks offer patterns, but the most effective scaling starts with team design that reduces the need to coordinate.

## First: reduce the need to scale

- Fewer, better teams often beat more teams (Brooks's law: adding people to a late project makes it later).
- **Feature teams** (cross-functional teams that deliver end-to-end features) need less coordination than **component teams** (a front-end team, a database team) whose work must always be combined.
- **Team Topologies** (Skelton and Pais) describes four team types: **stream-aligned** (deliver a flow of value for a product area), **platform** (provide self-service internal services), **enabling** (help others adopt new skills) and **complicated-subsystem** (specialists for hard components); and three interaction modes (collaboration, X-as-a-service, facilitating). Designing teams around value streams and clear interfaces reduces dependencies.
- Architecture matters: loosely coupled systems allow independent teams (Conway's law: systems mirror communication structures).

## The frameworks

| Framework | Scale | Core ideas |
| --- | --- | --- |
| **Nexus** (Scrum.org) | 3–9 Scrum teams | One Product Backlog and Product Owner; a Nexus Integration Team; Nexus events (planning, daily, review, retrospective) focused on integration and dependencies |
| **LeSS** (Large-Scale Scrum) | 2–8 teams; LeSS Huge for more | Minimal additions to Scrum; one Product Owner, one backlog, one Sprint for all teams; feature teams; descale organisational complexity |
| **Scrum@Scale** (Jeff Sutherland) | Any | A network of teams ("scrum of scrums"), Executive Action Team and Executive MetaScrum for organisational impediments and priorities |
| **SAFe** (Scaled Agile Framework) | Large enterprises | Agile Release Trains of 50–125 people, PI (Program Increment) Planning every 8–12 weeks, defined roles (Release Train Engineer, Product Management), portfolio levels; the most adopted and most prescriptive, often criticised as heavy |
| **Spotify model** | Inspiration, not a framework | Squads, tribes, chapters and guilds; Spotify itself says it was a snapshot, not a recipe |

## Common scaling practices

- **One Product Backlog** for one product, with a clear Product Owner (supported by area owners).
- **Shared Definition of Done** and continuous integration across teams, so there's one integrated Increment.
- **Joint planning** (Nexus Sprint Planning, PI Planning) to surface dependencies early.
- **Scrum of scrums** or similar daily/weekly coordination by team representatives.
- **Joint reviews** with stakeholders, and cross-team retrospectives.
- **Dependency boards** that visualise which items rely on other teams.

## Choosing

Start with the smallest effective setup: well-designed feature teams with one backlog (LeSS or Nexus style). Large regulated enterprises with many interdependent teams often adopt SAFe; adopt its practices deliberately rather than all at once. Measure outcomes (lead time, customer value), not framework compliance.

## Common mistakes

- **Scaling before single teams are effective.**
- **Component teams** that create endless dependencies.
- **Multiple Product Owners** with separate backlogs for one product.
- **Big-bang framework adoption** with new titles but the same behaviour.

## Try it

A company has 6 teams working on one e-commerce platform: a front-end team, a back-end team, a database team, a mobile team, a QA team and an operations team. Releases need all six to coordinate. Propose a better setup.

Possible answer: reorganise into 4 stream-aligned feature teams (for example catalogue and search, checkout and payments, orders and delivery, customer accounts), each with front-end, back-end, mobile, testing and operations skills; a platform team for shared infrastructure and CI/CD; one Product Owner with area product owners and one backlog; Nexus-style joint planning and integration; shared Definition of Done and continuous integration.

## Summary

- Reduce coordination with feature teams, Team Topologies and loosely coupled architecture before adding frameworks.
- Nexus and LeSS add little to Scrum; Scrum@Scale scales the team network; SAFe adds structured roles and PI Planning for large enterprises.
- Use one backlog, a shared DoD, joint planning and visible dependencies; measure outcomes.

## Key terms

- **Feature team:** A cross-functional team delivering end-to-end features.
- **Component team:** A team owning one technical layer or component.
- **Nexus:** Scrum.org's framework for 3–9 Scrum teams.
- **PI Planning:** SAFe's periodic joint planning event.
- **Conway's law:** Systems mirror the communication structure of organisations.
