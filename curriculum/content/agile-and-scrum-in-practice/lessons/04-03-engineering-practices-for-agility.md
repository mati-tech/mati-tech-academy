---
title: Engineering practices for agility
module: 4
position: 3
minutes: 30
objectives:
  - Explain how CI, TDD and pairing support agility
  - Manage technical debt visibly
  - Release small changes safely
skills: [scrum-practice, kanban-flow-management]
sources:
  - title: "Martin Fowler: Continuous Integration"
    url: https://martinfowler.com/articles/continuousIntegration.html
  - title: "DORA: Capabilities and metrics"
    url: https://dora.dev/
  - title: "Martin Fowler: Technical Debt Quadrant"
    url: https://martinfowler.com/bliki/TechnicalDebtQuadrant.html
---

## Why this matters

You can't deliver working software every two weeks if every release needs a month of manual testing and every change breaks something else. Agile processes depend on technical practices that keep code easy to change. Teams that adopt Scrum events but not the engineering practices slow down sprint by sprint ("flaccid Scrum", in Martin Fowler's words).

## Practices that enable frequent delivery

| Practice | What it is | Why it helps |
| --- | --- | --- |
| **Continuous integration (CI)** | Everyone merges small changes to the main branch at least daily; automated builds and tests run on every change | Integration problems appear in minutes, not at the end |
| **Automated tests** (unit, integration, end-to-end) | Tests run by CI | Confidence to change code; fast feedback |
| **Test-driven development (TDD)** | Write a failing test, make it pass, refactor | Testable design and a safety net |
| **Pair and mob programming** | Two (or more) people work on the same code together | Fewer defects, shared knowledge, less hand-off waiting |
| **Refactoring** | Improving code structure without changing behaviour | Keeps code easy to change |
| **Trunk-based development** | Short-lived branches (hours to a day) | Avoids painful merges |
| **Continuous delivery / deployment** | Every change that passes the pipeline can be (or is) released | Small, low-risk releases |
| **Feature flags** | Turn features on and off without deploying | Release incomplete work safely, test with some users |

(See the CI/CD Pipelines and Software Testing courses for the technical details.)

## Technical debt

**Technical debt** is the future cost of shortcuts and outdated design: like financial debt, it charges interest (every change takes longer). Martin Fowler's quadrant distinguishes deliberate vs inadvertent and reckless vs prudent debt; prudent, deliberate debt ("we'll ship now and refactor next sprint") can be a sensible choice if it's repaid.

Manage it visibly:

- Record debt items in the Product Backlog with their impact ("adding a payment method takes 3 weeks instead of 3 days").
- Reserve capacity (for example 15–20% per sprint) or include refactoring in the Definition of Done ("leave code better than you found it").
- Track signals: rising cycle time, bug counts, build time, change failure rate.

## Measuring delivery performance

The **DORA metrics** (from the State of DevOps research) are widely used:

- **Deployment frequency** and **lead time for changes** (speed).
- **Change failure rate** and **time to restore service** (stability).

High performers do well on both: speed and stability go together when practices are good.

## Quality in the Definition of Done

Make practices part of the DoD: tests written and passing in CI, code reviewed or paired, no new high-severity static-analysis warnings, deployed to staging. That way, quality isn't negotiated away under pressure.

## Common mistakes

- **Long-lived feature branches** merged at the end of the sprint.
- **Manual regression testing** before every release.
- **Invisible technical debt** that slows the team without explanation.
- **"Hardening sprints"** to fix quality problems that should have been prevented.

## Try it

A team's releases take a week of manual testing, and each sprint delivers less. List four practices you'd introduce, in order, and how you'd measure improvement.

Possible answer: (1) CI with automated builds and a first set of tests for the riskiest areas; (2) the Definition of Done requires tests for new code; (3) short-lived branches merged daily; (4) feature flags and an automated deployment to staging, then production. Measure lead time for changes, deployment frequency, change failure rate, time spent on manual testing and cycle time.

## Summary

- Agile delivery depends on CI, automated testing, TDD, pairing, refactoring, trunk-based development, continuous delivery and feature flags.
- Make technical debt visible and repay it with reserved capacity and DoD rules.
- Measure with DORA metrics; build quality into the Definition of Done.

## Key terms

- **Continuous integration:** Merging and testing changes frequently with automation.
- **TDD:** Test-driven development.
- **Technical debt:** Future cost of shortcuts in code and design.
- **Feature flag:** A switch to turn functionality on or off without deploying.
- **DORA metrics:** Four measures of software delivery performance.
