---
title: Life cycles and methodologies
module: 1
position: 2
minutes: 30
objectives:
  - Compare predictive, agile and hybrid life cycles
  - Describe PMBOK and PRINCE2
  - Choose an approach for a project
skills: [project-planning-scheduling]
sources:
  - title: "PMI: PMBOK Guide, 7th edition overview"
    url: https://www.pmi.org/standards/pmbok
  - title: "AXELOS: PRINCE2 principles"
    url: https://www.axelos.com/certifications/propath/prince2-project-management
  - title: "Agile Practice Guide (PMI and Agile Alliance)"
    url: https://www.pmi.org/standards/agile-practice-guide
---

## Why this matters

A data centre move and a new mobile app need different approaches. Forcing a detailed two-year plan onto uncertain product work fails; running a regulated infrastructure migration with no plan fails too. Choosing a life cycle that fits the project is one of the first and most important decisions.

## Life cycles

| Life cycle | How it works | Fits when |
|---|---|---|
| **Predictive (waterfall)** | Plan in detail up front; phases in sequence (requirements → design → build → test → deploy) | Requirements are clear and stable; changes are expensive (hardware, infrastructure, regulated systems) |
| **Iterative** | Repeat cycles that refine a solution | The solution needs exploring but scope is broadly known |
| **Incremental** | Deliver usable pieces one after another | Early value matters; scope can be split |
| **Agile** (Scrum, Kanban) | Short iterations delivering working increments with constant feedback | Requirements are uncertain and change; frequent delivery is possible |
| **Hybrid** | Mix: e.g. predictive for infrastructure and contracts, agile for software | Most real IT projects |

A typical hybrid: an ERP rollout with fixed vendor contract milestones and a go-live date (predictive) while integration and reports are built in two-week sprints (agile).

## PMBOK

The **PMBOK Guide** (Project Management Institute) is the most widely used body of knowledge. The 7th edition (2021) is principle-based: **12 principles** (stewardship, team, stakeholders, value, systems thinking, leadership, tailoring, quality, complexity, risk, adaptability, change) and **8 performance domains** (stakeholders, team, development approach and life cycle, planning, project work, delivery, measurement, uncertainty). Earlier editions described processes in groups (initiating, planning, executing, monitoring and controlling, closing), which are still widely used vocabulary. PMI's **PMP** and **CAPM** certifications are based on it.

## PRINCE2

**PRINCE2** (PRojects IN Controlled Environments), popular in the UK, Europe and government, is a process-based method with:

- **7 principles**: continued business justification, learn from experience, defined roles and responsibilities, manage by stages, manage by exception, focus on products, tailor to suit the project.
- **7 practices** (themes): business case, organising, plan, quality, risk, issues, progress.
- **7 processes**: from starting up and initiating a project, through directing, controlling stages and managing product delivery, to closing.

"Manage by exception" means the project board sets tolerances (for example ±10% cost) and only gets involved when a stage is forecast to exceed them.

## Choosing an approach

Questions to ask:

- How **clear and stable** are the requirements?
- How **costly is change** late in the project?
- Can we **deliver in increments** and get feedback?
- What do **contracts, regulators and governance** require?
- How experienced is the **team** with each approach?

Whatever you choose, **tailor** it: a three-month internal tool doesn't need the paperwork of a national banking system.

## Common mistakes

- **Waterfall for highly uncertain product work.**
- **"Agile" as an excuse for no planning** or no governance.
- **Applying a method in full** without tailoring.
- **Choosing by fashion** rather than project characteristics.

## Try it

Choose a life cycle for: (a) replacing all office network switches over a weekend; (b) building a new customer mobile app whose features aren't yet known; (c) a government system with a fixed legal deadline, a fixed-price vendor contract and a web portal for citizens.

Possible answer: (a) predictive: clear scope, a fixed cutover and expensive mistakes; (b) agile: uncertain requirements, frequent releases and feedback; (c) hybrid: predictive milestones for the contract and legal deadline, with the portal built iteratively with user testing.

## Summary

- Life cycles range from predictive to agile; most IT projects are hybrid.
- PMBOK 7 offers principles and performance domains; PRINCE2 offers principles, practices and processes, with management by stages and exception.
- Choose by requirement stability, cost of change, ability to deliver incrementally, governance and team experience, and always tailor.

## Key terms

- **Predictive life cycle:** Detailed up-front planning with sequential phases.
- **Agile life cycle:** Short iterations delivering working increments.
- **Hybrid approach:** A mix of predictive and agile practices.
- **PMBOK Guide:** PMI's project management standard.
- **PRINCE2:** A process-based project management method.
- **Management by exception:** Escalating only when tolerances are exceeded.
