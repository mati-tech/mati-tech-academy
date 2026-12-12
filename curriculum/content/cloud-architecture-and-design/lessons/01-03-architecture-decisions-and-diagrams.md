---
title: Architecture decisions and diagrams
module: 1
position: 3
minutes: 25
objectives:
  - Record important decisions with architecture decision records
  - Draw clear diagrams at the right level of detail with the C4 model
  - Present an architecture to technical and non-technical audiences
skills: [cloud-solution-architecture]
sources:
  - title: "Michael Nygard: Documenting Architecture Decisions"
    url: https://cognitect.com/blog/2011/11/15/documenting-architecture-decisions
  - title: "The C4 model for visualising software architecture"
    url: https://c4model.com/
  - title: "AWS Prescriptive Guidance: ADR process"
    url: https://docs.aws.amazon.com/prescriptive-guidance/latest/architectural-decision-records/adr-process.html
---

## Why this matters

Six months after a design, nobody remembers why the team chose DynamoDB over PostgreSQL or why there are two VPCs. New engineers re-open old debates; auditors ask questions nobody can answer. Short written decisions and clear diagrams are the cheapest way to make an architecture understandable, reviewable and maintainable.

## Architecture decision records (ADRs)

An **ADR** is a short document (one page) for each significant decision, kept in the repository:

```text
# ADR 007: Use Amazon Aurora PostgreSQL for the orders service

Status: Accepted (2026-03-10)    Deciders: platform team, orders team

## Context
Orders need ACID transactions across orders, payments and inventory reservations.
Expected 300 writes/s at peak, 5 TB in 3 years. Team has strong PostgreSQL skills.
Multi-AZ required (99.95% SLO); cross-region DR with RPO 5 min, RTO 1 h.

## Decision
Use Aurora PostgreSQL with one writer and two readers across three AZs,
plus an Aurora Global Database secondary in eu-west-1 for DR.

## Alternatives considered
- RDS PostgreSQL Multi-AZ: cheaper, but slower failover and no managed cross-region DR.
- DynamoDB: scales further, but no relational transactions across entities; team unfamiliar.

## Consequences
+ Familiar SQL, fast failover, managed DR.
- ~35% higher cost than RDS; some lock-in to Aurora features.
- Must revisit if writes exceed ~5,000/s.
```

Rules: number them, never delete (supersede with a new ADR instead), write them when the decision is made, and keep them short. Not every choice needs one: only those that are significant, costly to reverse, or likely to be questioned.

## Diagrams with the C4 model

Diagrams fail when they mix every level of detail. The **C4 model** uses four zoom levels:

1. **Context:** the system as one box, its users and the external systems it talks to. For everyone, including managers.
2. **Containers:** the deployable pieces (web app, API, database, queue, mobile app) and how they communicate. The most useful level for most discussions.
3. **Components:** the main parts inside one container.
4. **Code:** class diagrams, rarely worth drawing by hand.

Cloud-specific **deployment diagrams** add accounts, regions, AZs, VPCs and subnets.

Good diagram habits:

- A **title**, a **legend** and a **date/version**.
- Label every arrow with what flows and how (`HTTPS/JSON`, `SQL`, `events via SQS`).
- Show **trust boundaries** (internet, VPC, accounts).
- Use official provider icons sparingly; boxes with clear text beat a wall of icons.
- Keep diagrams as code where possible (Structurizr DSL, Mermaid, diagrams-as-code in Python) so they're versioned and reviewed with the system.

```text
flowchart LR
  user[Student - browser/app] -->|HTTPS| cdn[CloudFront CDN]
  cdn --> alb[Application Load Balancer]
  alb --> api[Course API - ECS Fargate, 3 AZs]
  api -->|SQL| db[(Aurora PostgreSQL)]
  api -->|events| q[SQS] --> worker[Grading workers - Lambda]
  api --> s3[(S3 - course videos)]
```

(A Mermaid flowchart like this renders in GitHub, GitLab and many wikis.)

## Presenting an architecture

- Start with the **problem and requirements**, then the context diagram.
- Show the container diagram and walk through one or two **key user journeys**.
- Present **decisions and trade-offs** (ADRs), **risks** and **costs**.
- Adapt depth to the audience: business leaders care about cost, risk and timelines; engineers about interfaces, failure modes and operations.
- Invite challenge; a design review that finds problems is a success.

## Common mistakes

- **No record of why**, so decisions get re-argued.
- **One enormous diagram** with every service and arrow.
- **Unlabelled arrows** and no legend.
- **Diagrams that are never updated** after the system changes.

## Try it

1. Write the context section of an ADR for choosing between Cloud Run and GKE for a small team's three APIs.
2. Which C4 level would you show a ministry official deciding whether to fund a project?

Possible answers: 1. "Three stateless HTTP APIs, about 50 requests/s each, a team of 4 developers with no Kubernetes experience; need autoscaling to zero for low-traffic periods, HTTPS, private access to Cloud SQL, deployments from GitHub Actions; budget sensitive." 2. The context diagram (system, users, external systems), plus a simple overview of costs, risks and benefits; container-level detail only if asked.

## Summary

- ADRs record context, decision, alternatives and consequences for significant choices; keep and supersede them.
- The C4 model gives clear diagrams at context, container, component and code levels; add deployment diagrams for cloud specifics.
- Label arrows, show trust boundaries, keep diagrams as code and current.
- Present from problem to design to trade-offs, tailored to the audience.

## Key terms

- **ADR:** Architecture decision record.
- **C4 model:** Context, containers, components and code diagrams.
- **Container (C4):** A separately deployable or runnable part of a system.
- **Deployment diagram:** A view mapping software onto infrastructure.
- **Diagrams as code:** Diagrams defined in text and versioned.
