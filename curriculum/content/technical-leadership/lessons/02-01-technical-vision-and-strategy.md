---
title: Technical vision and strategy
module: 2
position: 1
minutes: 35
objectives:
  - Write a technical vision
  - Turn vision into a strategy and roadmap
  - Align technical work with business goals
skills: [technical-direction]
sources:
  - title: "Will Larson: Writing engineering strategy"
    url: https://lethain.com/eng-strategies/
  - title: "Richard Rumelt: Good Strategy Bad Strategy"
    url: https://www.goodstrategybadstrategy.com/
  - title: "Tanya Reilly: The Staff Engineer's Path, chapter on vision and strategy"
    url: https://www.oreilly.com/library/view/the-staff-engineers/9781098118723/
---

## Why this matters

Without a shared technical direction, every team optimises locally: one adopts a new framework, another builds its own deployment tooling, a third postpones the database upgrade indefinitely. Years later the organisation has a fragmented, expensive estate nobody chose. A **vision** describes where you want to be; a **strategy** explains how you'll get there given real constraints. Writing them is one of the highest-leverage things a technical leader does.

## Vision versus strategy

- A **technical vision** describes a desirable future state in 2–3 years, concretely enough that people can imagine working in it: "Any engineer can safely deploy their service to production in under 30 minutes, with automated tests, progressive rollout and dashboards by default; new services start from a template with security and observability built in."
- A **strategy** (Richard Rumelt's "kernel") has three parts: a **diagnosis** of the current challenge, a **guiding policy** (the approach and what you'll choose not to do), and **coherent actions**. Bad strategy is a list of goals or buzzwords without a diagnosis or choices.

Example strategy kernel:

- *Diagnosis*: deployments take two days, require a specialist and fail one in five times; teams batch changes, which makes failures larger and slows feature delivery; incidents are found by customers.
- *Guiding policy*: invest in a shared delivery platform rather than per-team tooling; standardise on one CI/CD path for new and changed services; prioritise automation of the riskiest manual steps; don't migrate stable legacy services until they need to change.
- *Actions*: build service templates and a CI/CD pipeline (Q1); migrate the three most frequently changed services (Q2); add progressive rollout and automated rollback (Q2–Q3); define SLOs and dashboards for top services (Q3); measure DORA metrics monthly (lesson 2.3).

## Writing it

1. **Gather input**: talk to engineers, product, operations and leadership; read incident reviews and metrics; find recurring pain.
2. **Draft** in writing: diagnosis first, then vision and strategy, with explicit trade-offs.
3. **Share early and widely** as an RFC (lesson 2.2); incorporate feedback; show what changed.
4. **Get sponsorship** from leadership who own priorities and budget.
5. **Translate into a roadmap** of milestones tied to business outcomes, with owners.
6. **Revisit** every 6–12 months; strategies are hypotheses.

## Aligning with the business

Technical strategy must connect to business goals, or it will lose every prioritisation discussion. Translate: "faster, safer deployments" becomes "ship customer-requested features in weeks instead of months and halve customer-facing incidents"; "replace the legacy billing module" becomes "enable new pricing models marketing has asked for and reduce billing errors that cost X per month". Use the language of outcomes, risk and cost.

## Common mistakes

- **Visions without strategy** (inspiring words, no plan).
- **Strategies without diagnosis** (solutions looking for problems).
- **Trying to do everything**: a strategy that excludes nothing isn't a strategy.
- **Writing alone** and presenting a finished document.
- **Never revisiting** as conditions change.

## Try it

Write a strategy kernel (diagnosis, guiding policy, three actions) for a team whose test suite takes 90 minutes and fails randomly 30% of the time.

Possible answer: *Diagnosis*: slow, flaky tests make engineers rerun builds, skip tests locally and merge large batches; failures are ignored ("just rerun"), so real bugs slip through. *Guiding policy*: treat test reliability as a product with an owner; quarantine flaky tests immediately rather than tolerate them; move slow end-to-end checks to a later pipeline stage; prefer fast unit and contract tests. *Actions*: (1) track flaky tests automatically and quarantine any test failing intermittently, with a ticket to fix within two weeks; (2) parallelise the suite and split it into a 10-minute pre-merge stage and a post-merge stage; (3) replace the 20 slowest end-to-end tests with contract tests over the next quarter; measure build time and flake rate weekly.

## Summary

- A vision describes a concrete future; a strategy has a diagnosis, a guiding policy with choices, and coherent actions.
- Write it with broad input, share it as an RFC, secure sponsorship, translate it into a roadmap and revisit it.
- Connect technical strategy to business outcomes, risk and cost.

## Key terms

- **Technical vision:** A description of a desirable future technical state.
- **Strategy kernel:** Diagnosis, guiding policy and coherent actions.
- **Diagnosis:** An explanation of the core challenge.
- **Guiding policy:** The chosen approach, including what not to do.
- **Roadmap:** Milestones over time implementing a strategy.
